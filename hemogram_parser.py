"""
Extractor y parser de valores hematológicos del analizador BCC3600
"""
from typing import Dict, Optional, List
from datetime import datetime
from astm_protocol import ASTMProtocol


class HemogramParser:
    """Extrae y organiza los valores del hemograma desde mensajes ASTM"""
    
    def __init__(self):
        self.current_sample = {}
        self.results = []
        
    def parse_result_record(self, fields: List[str]) -> Optional[Dict[str, any]]:
        """
        Parsea un registro de resultado (R)
        Formato: R|Seq|^^^TestCode|Value|Units|RefRange|Flags|||
        """
        if len(fields) < 5:
            return None
        
        try:
            # Extraer información del test
            test_info = fields[2].split('^') if len(fields) > 2 else []
            test_code = test_info[-1] if test_info else ""
            
            value = fields[3] if len(fields) > 3 else ""
            units = fields[4] if len(fields) > 4 else ""
            ref_range = fields[5] if len(fields) > 5 else ""
            flags = fields[6] if len(fields) > 6 else ""
            
            # Mapeo de códigos de test a nombres descriptivos
            test_names = {
                'WBC': 'Leucocitos',
                'LYM#': 'Linfocitos (absoluto)',
                'MXD#': 'Células mixtas (absoluto)',
                'NEUT#': 'Neutrófilos (absoluto)',
                'LYM%': 'Linfocitos (%)',
                'MXD%': 'Células mixtas (%)',
                'NEUT%': 'Neutrófilos (%)',
                'RBC': 'Eritrocitos',
                'HGB': 'Hemoglobina',
                'MCV': 'Volumen corpuscular medio',
                'MCH': 'Hemoglobina corpuscular media',
                'MCHC': 'Concentración HB corpuscular media',
                'RDW_CV': 'Amplitud distribución eritrocitaria CV',
                'RDW_SD': 'Amplitud distribución eritrocitaria SD',
                'HCT': 'Hematocrito',
                'PLT': 'Plaquetas',
                'MPV': 'Volumen plaquetario medio',
                'PDW': 'Amplitud distribución plaquetaria',
                'PCT': 'Plaquetocrito',
                'P_LCR': 'Ratio células grandes plaquetarias',
                'P_LCC': 'Conteo células grandes plaquetarias',
            }
            
            result = {
                'test_code': test_code,
                'test_name': test_names.get(test_code, test_code),
                'value': value,
                'units': units,
                'ref_range': ref_range,
                'flags': flags,
                'is_abnormal': 'H' in flags or 'L' in flags
            }
            
            return result
            
        except Exception as e:
            print(f"Error parseando resultado: {e}")
            return None
    
    def parse_order_record(self, fields: List[str]) -> Optional[Dict[str, str]]:
        """
        Parsea un registro de orden (O)
        Formato: O|Seq|SampleID^|||TestType||DateTime|||...
        """
        if len(fields) < 3:
            return None
        
        try:
            sample_info = fields[1].split('^') if len(fields) > 1 else []
            sample_id = sample_info[0] if sample_info else ""
            
            test_type = fields[4] if len(fields) > 4 else ""
            order_datetime = fields[6] if len(fields) > 6 else ""
            result_datetime = fields[12] if len(fields) > 12 else ""
            sample_type = fields[14] if len(fields) > 14 else ""
            
            return {
                'sample_id': sample_id,
                'test_type': test_type,
                'order_datetime': order_datetime,
                'result_datetime': result_datetime,
                'sample_type': sample_type
            }
        except Exception as e:
            print(f"Error parseando orden: {e}")
            return None
    
    def process_message(self, message: str) -> Optional[Dict]:
        """
        Procesa un mensaje ASTM completo y extrae la información
        """
        fields = ASTMProtocol.extract_fields(message)
        record_type = ASTMProtocol.get_record_type(fields)

        if record_type == 'Header':
            # Si ya hay una muestra previa con resultados, márcala como completa
            if self.current_sample and self.current_sample.get('results'):
                complete_sample = self.current_sample.copy()
                self.results.append(complete_sample)
                # Notificar hemograma completo ANTES de iniciar nueva muestra
                self.current_sample = {
                    'timestamp': datetime.now().isoformat(),
                    'analyzer': 'BCC3600',
                    'results': []
                }
                return {'type': 'complete', 'data': complete_sample}
            # Si no, solo inicia nueva muestra
            self.current_sample = {
                'timestamp': datetime.now().isoformat(),
                'analyzer': 'BCC3600',
                'results': []
            }
            return {'type': 'header', 'data': fields}

        elif record_type == 'Order':
            # Información de la muestra
            order_info = self.parse_order_record(fields)
            if order_info:
                self.current_sample.update(order_info)
            return {'type': 'order', 'data': order_info}

        elif record_type == 'Result':
            # Resultado de un parámetro
            result = self.parse_result_record(fields)
            if result and result['test_code'] not in ['WBCIncrease', 'WBCDecrease', 'LYMIncrease',
                                                       'LYMDecrease', 'NEUIncrease', 'NEUDecrease',
                                                       'Anisocytosis', 'Microcytosis', 'Macrocytosis',
                                                       'Hypochromia', 'Anemia', 'Erythrocytosis',
                                                       'Turbidity', 'Thrombocytopenia', 'Thrombocytosis',
                                                       'WBC Histogram.MA', 'RBC Histogram.MA', 'PLT Histogram.MA']:
                # Solo incluir resultados principales, no flags ni histogramas
                self.current_sample['results'].append(result)
            return {'type': 'result', 'data': result}

        elif record_type == 'Terminator':
            # Fin de transmisión, retornar muestra completa
            complete_sample = self.current_sample.copy()
            self.results.append(complete_sample)
            return {'type': 'complete', 'data': complete_sample}

        return None
    
    def get_hemogram_summary(self) -> Dict:
        """
        Retorna un resumen del último hemograma procesado
        """
        if not self.current_sample or 'results' not in self.current_sample:
            return {}
        
        summary = {
            'sample_id': self.current_sample.get('sample_id', 'N/A'),
            'timestamp': self.current_sample.get('timestamp', ''),
            'sample_type': self.current_sample.get('sample_type', ''),
            'parameters': {},
            'abnormal_count': 0
        }
        
        for result in self.current_sample.get('results', []):
            summary['parameters'][result['test_code']] = {
                'name': result['test_name'],
                'value': result['value'],
                'units': result['units'],
                'ref_range': result['ref_range'],
                'is_abnormal': result['is_abnormal'],
                'flags': result['flags']
            }
            if result['is_abnormal']:
                summary['abnormal_count'] += 1
        
        return summary

import os
import requests
from typing import Optional
from dotenv import load_dotenv

# Carrega variáveis de ambiente do arquivo .env
load_dotenv()

# URL base do LibreTranslate (configurável via .env)
BASE_URL = os.getenv('LIBRETRANSLATE_URL', 'http://localhost:5000')
TRANSLATE_URL = f"{BASE_URL}/translate"
DETECT_URL = f"{BASE_URL}/detect"
FILE_TRANSLATE_URL = f"{BASE_URL}/translate_file"

class TranslatorEngine:
    """
    Camada de abstração e comunicação com o serviço LibreTranslate.
    Responsável por detectar o idioma de origem e traduzir o texto.
    
    A comunicação usa o protocolo HTTP e a biblioteca requests, 
    conversando com o contêiner Docker na porta 5000.
    """
    def __init__(self, target_lang: str):
        # Idioma de destino (ex: 'pt', 'en').
        self.target_lang = target_lang

    def _make_post_request(self, url: str, payload: dict) -> Optional[dict]:
        """
        Método utilitário privado para lidar com requisições POST, erros de rede e HTTP.
        Centraliza a lógica de tratamento de falhas.
        """
        try:
            # Define um timeout para evitar que o programa trave se o Docker estiver lento
            response = requests.post(url, json=payload, timeout=15)
            response.raise_for_status() # Levanta exceção para erros HTTP 4xx/5xx
            return response.json()
            
        except requests.exceptions.Timeout:
            print(f"🔴 ERRO: A requisição para {url} excedeu o tempo limite. Verifique o desempenho do seu contêiner Docker.")
            return None
        except requests.exceptions.ConnectionError:
            print(f"🔴 ERRO: Não foi possível conectar ao servidor em {BASE_URL}. Verifique se o Docker está ativo e o contêiner LibreTranslate está rodando.")
            return None
        except requests.exceptions.RequestException as e:
            # Captura outros erros de requisição (ex: falha de DNS, HTTP 4xx/5xx)
            print(f"🔴 ERRO na comunicação com a API em {url}: {e}")
            return None
        except Exception as e:
            print(f"🔴 ERRO inesperado durante a requisição: {e}")
            return None

    def detect_language(self, text: str) -> str:
        """
        Detecta o idioma de origem de um texto.
        Retorna o código do idioma (ex: 'en', 'pt') ou 'und' (undefined) se falhar.
        """
        if not text or not text.strip():
            return 'und'
            
        # Usa apenas uma amostra do texto para detecção
        sample_text = text.strip()[:100] 

        payload = {'q': sample_text}
        
        result = self._make_post_request(DETECT_URL, payload)

        if result and isinstance(result, list) and result and 'lang' in result[0]:
            return result[0]['lang']
        
        return 'und' # Retorna 'und' se a detecção falhar

    def translate(self, text: str, source_lang: str) -> str:
        """
        Traduz um texto simples (linha a linha) para o idioma de destino.
        Retorna o texto traduzido ou o texto original em caso de falha.
        """
        if not text.strip():
            return ""

        payload = {
            'q': text,
            'source': source_lang,
            'target': self.target_lang,
            'format': 'html'  # Usa modo HTML para preservar tags como <i>, <b>, etc.
        }
        
        result = self._make_post_request(TRANSLATE_URL, payload)

        if result and 'translatedText' in result:
            return result['translatedText']
        
        # Em caso de falha (erro de conexão, timeout, etc.), retorna o texto original.
        return text
    
    def translate_file(self, file_path: str, source_lang: str) -> bytes:
        """
        Traduz um arquivo completo usando o endpoint de upload da API LibreTranslate.
        Suporta vários formatos: .txt, .docx, .pptx, .epub, .html, .odt, .pdf, etc.
        
        Args:
            file_path: Caminho completo do arquivo a ser traduzido.
            source_lang: Código do idioma de origem ou "auto" para detecção automática.
            
        Returns:
            Conteúdo binário do arquivo traduzido.
            
        Raises:
            IOError: Se houver problemas ao abrir o arquivo.
            RequestException: Se houver falha na comunicação com a API.
        """
        if not os.path.exists(file_path):
            raise IOError(f"Arquivo não encontrado: {file_path}")
        
        try:
            with open(file_path, 'rb') as f:
                # Prepara o arquivo para envio (multipart/form-data)
                files = {'file': (os.path.basename(file_path), f)}
                
                # Prepara os dados do formulário
                data = {
                    'source': source_lang,
                    'target': self.target_lang
                }
                
                # Envia a requisição com timeout
                print(f"📤 Enviando arquivo para tradução: {os.path.basename(file_path)}")
                response = requests.post(
                    FILE_TRANSLATE_URL,
                    data=data,
                    files=files,
                    timeout=60  # Timeout maior para arquivos grandes
                )
                
                # Verifica se a resposta foi bem-sucedida
                response.raise_for_status()
                
                print(f"✅ Arquivo traduzido com sucesso!")
                return response.content
                
        except requests.exceptions.Timeout:
            print(f"🔴 ERRO: A requisição para {FILE_TRANSLATE_URL} excedeu o tempo limite.")
            raise
        except requests.exceptions.ConnectionError:
            print(f"🔴 ERRO: Não foi possível conectar ao servidor em {BASE_URL}.")
            raise
        except requests.exceptions.RequestException as e:
            print(f"🔴 ERRO na comunicação com a API: {e}")
            raise
        except IOError as e:
            print(f"🔴 ERRO ao abrir o arquivo: {e}")
            raise
        except Exception as e:
            print(f"🔴 ERRO inesperado: {e}")
            raise
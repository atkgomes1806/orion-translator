import os
import re
from typing import List
from .translator_engine import TranslatorEngine
from .subtitle_parser import SubtitleParser


class TranslationOrchestrator:
    """
    Orquestrador principal do processo de tradução de legendas.
    Coordena o parser de legendas e o engine de tradução, processando
    o arquivo SRT em lotes otimizados para a API.
    """
    
    # Número de linhas de legenda processadas por requisição à API
    BATCH_SIZE = 15
    
    def __init__(self, target_lang: str, translator_engine: TranslatorEngine):
        """
        Inicializa o orquestrador.
        
        Args:
            target_lang: Código do idioma de destino (ex: 'pt', 'en', 'es').
            translator_engine: Instância configurada do TranslatorEngine.
        """
        self.target_lang = target_lang
        self.translator_engine = translator_engine
    
    def _split_into_batches(self, items: List[str], batch_size: int) -> List[List[str]]:
        """
        Função auxiliar que divide uma lista em sublistas (chunks) de tamanho fixo.
        
        Args:
            items: Lista de itens a serem divididos.
            batch_size: Tamanho de cada lote.
            
        Returns:
            Lista de lotes, onde cada lote é uma lista de itens.
        """
        batches = []
        for i in range(0, len(items), batch_size):
            batches.append(items[i:i + batch_size])
        return batches
    
    def process_srt_file(self, file_path: str, source_lang="auto", progress_callback=None) -> str:
        """
        Processa um arquivo SRT completo: lê, detecta idioma, traduz em lotes e salva.
        
        Args:
            file_path: Caminho completo do arquivo SRT a ser traduzido.
            source_lang: Código do idioma de origem ou "auto" para detecção automática.
            progress_callback: Função opcional para reportar progresso (0.0 a 1.0).
            
        Returns:
            O caminho do novo arquivo SRT traduzido.
            
        Raises:
            IOError: Se houver problemas ao ler ou escrever arquivos.
        """
        print(f"📂 Lendo arquivo: {file_path}")
        
        # 1. Lê o arquivo SRT usando o SubtitleParser
        original_subtitles = SubtitleParser.read_srt(file_path)
        
        # 2. Extrai todos os textos das legendas
        original_texts = [sub.text for sub in original_subtitles]
        
        if not original_texts:
            raise ValueError("O arquivo SRT está vazio ou não contém legendas válidas.")
        
        # 3. Detecta o idioma de origem (somente se source_lang == "auto")
        if source_lang == "auto":
            # Concatena os textos e pega os primeiros 500 caracteres
            sample_text = " ".join(original_texts)[:500]
            print(f"🔍 Detectando idioma de origem...")
            detected_lang = self.translator_engine.detect_language(sample_text)
            
            # Fallback quando idioma não pôde ser detectado pela API
            if detected_lang == 'und':
                print("⚠️ Idioma não identificado na amostra. Mudando para 'auto'.")
                source_lang = 'auto'
            else:
                print(f"✅ Idioma detectado: {detected_lang}")
                source_lang = detected_lang
        else:
            # Pula detecção e usa o idioma fornecido diretamente
            print(f"📌 Usando idioma de origem definido: {source_lang}")
        
        # 4. Divide os textos em lotes para processamento otimizado
        batches = self._split_into_batches(original_texts, self.BATCH_SIZE)
        print(f"📦 Processando {len(original_texts)} legendas em {len(batches)} lotes de até {self.BATCH_SIZE} itens...")
        
        # 5. Traduz cada lote e armazena os resultados
        translated_texts = []
        for idx, batch in enumerate(batches, 1):
            print(f"⚙️  Traduzindo lote {idx}/{len(batches)}...")
            
            # Atualiza o progresso
            if progress_callback:
                progress = idx / len(batches)
                progress_callback(progress)
            
            for text in batch:
                translated_text = self.translator_engine.translate(text, source_lang)
                translated_texts.append(translated_text)
        
        print(f"✅ Tradução completa: {len(translated_texts)} legendas traduzidas.")
        
        # 6. Determina o novo caminho do arquivo traduzido usando regex
        # Verifica se o nome já tem padrão 'arquivo.en.srt'
        match = re.search(r'\.([a-z]{2,3})\.srt$', file_path, re.IGNORECASE)
        if match:
            # Se encontrar algo como "arquivo.en.srt", troca por "arquivo.pt.srt"
            output_path = re.sub(r'\.[a-z]{2,3}\.srt$', f'.{self.target_lang}.srt', file_path, flags=re.IGNORECASE)
        else:
            # Fallback para o comportamento antigo ("arquivo_pt.srt")
            base_path, ext = os.path.splitext(file_path)
            output_path = f"{base_path}_{self.target_lang}{ext}"
        
        # 7. Salva o arquivo traduzido usando o SubtitleParser
        print(f"💾 Salvando arquivo traduzido: {output_path}")
        SubtitleParser.write_translated_srt(original_subtitles, translated_texts, output_path)
        
        print(f"🎉 Processo concluído com sucesso!")
        
        # 8. Retorna o caminho do arquivo traduzido
        return output_path
    
    def process_document(self, file_path: str, source_lang: str) -> str:
        """
        Processa documentos (não-SRT) usando o endpoint de tradução de arquivos da API.
        Suporta: .txt, .docx, .pptx, .epub, .html, .odt, .pdf
        
        Args:
            file_path: Caminho completo do documento a ser traduzido.
            source_lang: Código do idioma de origem ou "auto" para detecção automática.
            
        Returns:
            O caminho do novo documento traduzido.
            
        Raises:
            Exception: Se houver falha na tradução do documento.
        """
        print(f"📄 Processando documento via API Nativa... (Isso pode levar tempo)")
        
        try:
            # Chama o método de tradução de arquivo do engine
            content = self.translator_engine.translate_file(file_path, source_lang)
            
            if content:
                # Obtém a extensão original do arquivo para manter a formatação
                base_path, ext = os.path.splitext(file_path)
                
                # Verifica se há padrão de idioma no nome (ex: documento.en.txt)
                match = re.search(r'\.([a-z]{2,3})\.[^.]+$', file_path, re.IGNORECASE)
                if match:
                    # Substitui o código do idioma anterior
                    output_path = re.sub(
                        r'\.[a-z]{2,3}(\.[^.]+)$',
                        f'.{self.target_lang}\\1',
                        file_path,
                        flags=re.IGNORECASE
                    )
                else:
                    # Adiciona o código do idioma antes da extensão
                    output_path = f"{base_path}_{self.target_lang}{ext}"
                
                # Salva o conteúdo binário no novo arquivo
                with open(output_path, 'wb') as f:
                    f.write(content)
                
                print(f"💾 Documento salvo: {output_path}")
                print(f"🎉 Tradução concluída com sucesso!")
                
                return output_path
            else:
                raise Exception("Conteúdo traduzido está vazio.")
                
        except Exception as e:
            print(f"🔴 Falha na tradução do documento: {e}")
            raise Exception(f"Falha na tradução do documento. Verifique o console. Detalhes: {e}")
    
    def process_file(self, file_path: str, source_lang: str, progress_callback=None) -> str:
        """
        Método unificado para processar qualquer tipo de arquivo suportado.
        Decide automaticamente entre process_srt_file e process_document.
        
        Args:
            file_path: Caminho completo do arquivo a ser traduzido.
            source_lang: Código do idioma de origem ou "auto" para detecção automática.
            progress_callback: Função opcional para reportar progresso (apenas para SRT).
            
        Returns:
            O caminho do arquivo traduzido.
            
        Raises:
            ValueError: Se a extensão do arquivo não for suportada.
        """
        # Obtém a extensão do arquivo (case-insensitive)
        _, ext = os.path.splitext(file_path)
        ext_lower = ext.lower()
        
        # Decide qual método usar baseado na extensão
        if ext_lower == '.srt':
            # Usa o processamento otimizado para SRT (linha por linha)
            return self.process_srt_file(file_path, source_lang, progress_callback)
        elif ext_lower in ['.txt', '.docx', '.pptx', '.epub', '.html', '.odt', '.pdf']:
            # Usa o processamento via API nativa para documentos
            return self.process_document(file_path, source_lang)
        else:
            raise ValueError(f"Extensão não suportada: {ext}. Extensões válidas: .srt, .txt, .docx, .pptx, .epub, .html, .odt, .pdf")

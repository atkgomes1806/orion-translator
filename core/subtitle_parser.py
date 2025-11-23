import pysrt
import os
from typing import List

class SubtitleParser:
    """
    Classe responsável por toda a manipulação de arquivos de legenda SRT.
    Lê o arquivo para extrair o texto e reconstrói o arquivo com o texto traduzido.
    """

    @staticmethod
    def read_srt(file_path: str) -> pysrt.SubRipFile:
        """
        Lê um arquivo .srt e retorna o objeto SubRipFile que contém todos os blocos de legenda.
        
        Args:
            file_path: Caminho completo do arquivo SRT.
        
        Returns:
            Um objeto pysrt.SubRipFile.
            
        Raises:
            IOError: Se o arquivo não puder ser lido ou parseado.
        """
        if not os.path.exists(file_path):
            raise IOError(f"Arquivo não encontrado: {file_path}")
            
        try:
            # pysrt.open() é ideal para lidar com a complexidade do formato SRT
            subtitles = pysrt.open(file_path)
            return subtitles
        except Exception as e:
            # Captura qualquer erro que pysrt possa ter durante o parse.
            raise IOError(f"Falha ao ler ou parsear o arquivo SRT: {e}")

    @staticmethod
    def write_translated_srt(
        original_subtitles: pysrt.SubRipFile, 
        translated_texts: List[str], 
        output_path: str
    ) -> None:
        """
        Reconstrói o arquivo SRT usando a estrutura (tempos) original
        e substitui o texto pelo conteúdo traduzido.
        
        Args:
            original_subtitles: O objeto SubRipFile original.
            translated_texts: Uma lista de strings com o texto traduzido.
            output_path: O caminho onde o novo arquivo deve ser salvo.
            
        Raises:
            ValueError: Se o número de textos traduzidos não corresponder ao original.
        """
        if len(original_subtitles) != len(translated_texts):
            raise ValueError(
                f"Erro de sincronização: {len(original_subtitles)} blocos originais vs. {len(translated_texts)} textos traduzidos."
            )

        # Cria uma cópia dos blocos de legenda para modificação
        new_subtitles = original_subtitles[:]
        
        # Itera e substitui o texto mantendo o objeto (e seus timestamps)
        for i, item in enumerate(new_subtitles):
            item.text = translated_texts[i]
            
        # Salva o arquivo no caminho especificado
        new_subtitles.save(output_path, encoding='utf-8')
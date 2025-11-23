# 📊 Orion Translator v2.0 - Documentação Completa

Aplicação desktop moderna para tradução de **legendas SRT** e **documentos** (PDF, DOCX, TXT, etc.) utilizando a API **LibreTranslate**. Interface gráfica intuitiva com suporte a tradução em lote, detecção automática de idioma e processamento assíncrono.

---

## ✨ Funcionalidades

- ✅ **Tradução assíncrona** de arquivos SRT (legendas)
- ✅ **Suporte a documentos** (PDF, DOCX, TXT, PPTX, EPUB, HTML, ODT) via API nativa
- ✅ **Detecção automática** de idioma com fallback para modo 'auto'
- ✅ **Seleção explícita** de idioma de origem (otimização de performance)
- ✅ **Interface gráfica moderna** com CustomTkinter (tema dark)
- ✅ **Barra de progresso** em tempo real
- ✅ **Processamento em lotes** otimizado (até 15 legendas por requisição)
- ✅ **Preservação de formatação** (tags HTML em legendas)

---

## 📋 Pré-requisitos

1. **Docker** instalado ([Download aqui](https://www.docker.com/products/docker-desktop))
2. **Python 3.8+** instalado ([Download aqui](https://www.python.org/downloads/))

---

## 🚀 Executando a API LibreTranslate

### Opção 1: Docker (Recomendado)

```bash
docker run -ti --rm -p 5000:5000 libretranslate/libretranslate
```

### Opção 2: API Remota

Se preferir usar uma API remota, edite o arquivo `.env`:

```env
LIBRETRANSLATE_URL=https://sua-api-remota.com
```

---

## ▶️ Executando a Aplicação

```bash
python main.py
```

### Uso da Interface

#### **Tradução de Arquivos:**
1. Selecione idioma de origem (ou deixe "auto")
2. Selecione idioma de destino
3. Clique em "Selecionar Arquivos"
4. Escolha um ou mais arquivos (.srt, .txt, .docx, .pdf, etc.)
5. Clique em "Traduzir Selecionados"
6. Acompanhe o progresso na barra e logs

#### **Tradução de Texto:**
1. Cole ou digite o texto na caixa superior
2. Selecione idiomas origem/destino
3. Clique em "Traduzir Texto"
4. Veja o resultado na caixa inferior

---

## 📊 Formatos Suportados

| Extensão | Processamento       |
|----------|---------------------|
| `.srt`   | Linha por linha (otimizado) |
| `.txt`   | Upload completo     |
| `.docx`  | Upload completo     |
| `.pptx`  | Upload completo     |
| `.epub`  | Upload completo     |
| `.html`  | Upload completo     |
| `.odt`   | Upload completo     |
| `.pdf`   | Upload completo     |

---

## 📚 Documentação Técnica

Para detalhes completos sobre arquitetura, fluxos de dados e implementação, consulte o [**project_report.md**](./project_report.md).

---

## 👤 Créditos

**Desenvolvido por:** Arthur Gomes Soares

---

## 📄 Licença

Este projeto é de código aberto e está disponível sob a [Licença MIT](LICENSE).
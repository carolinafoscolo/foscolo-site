# Fóscolo & Company Edições

Site editorial independente, em português, inglês, espanhol, francês e chinês.

Publicado em https://www.foscolo.com.br pelo GitHub Pages. A branch `main` contém o site pronto: não há dependência de framework, banco de dados ou serviço de formulário.

## Editar e publicar

1. Edite os textos em `content/{pt,en,es,fr,zh}.json`.
2. Edite a estrutura compartilhada em `scripts/build.py`, os estilos em `assets/site.css` e o menu em `assets/site.js`.
3. Localmente, execute `python3 scripts/build.py` para gerar as páginas e o sitemap.
4. O workflow `Build static site` reconstrói e valida os HTMLs gerados ao receber mudanças de conteúdo ou do gerador.

As URLs anteriores permanecem disponíveis. `content/legacy.json` preserva o ensaio inaugural e o manifesto nos cinco idiomas. Imagens antigas continuam nos endereços originais para não quebrar referências externas; o novo layout usa `assets/images/`.

## Conteúdo atualizado · dezembro de 2026

- A segunda edição brasileira de **Notas sobre cuidado, risco e conhecimento**, revista e ampliada, foi lançada em português em 8 de dezembro de 2026: capa dura, 174 páginas, ISBN 978-65-02-49347-2, preço de R$ 78,90. Encomendas diretas por e-mail ou Instagram, com sinal de 50% (R$ 39,45).
- A edição Kindle em português pode ser encontrada nas lojas Amazon Brasil e Amazon.com; preços e disponibilidade dependem da loja.
- A primeira edição de **Notes on Care, Risk & Knowledge**, em inglês, tinha 64 páginas. Os 54 exemplares impressos no Brasil foram distribuídos; as ofertas internacionais têm páginas próprias na Amazon.com.
- **Todos ou nenhum? — Livro I: A matéria aprende a respirar** continua em preparação, sem data ou condições de venda anunciadas.
- A biografia da autora e a página de pesquisa refletem a iniciação científica CNPq/UFMG (dezembro de 2022 a novembro de 2025), a experiência de mediação cultural na Casa do Baile em 2026 e a apresentação aceita na ASEH em março–abril de 2027.
- SHOT 2026 aparece como atividade realizada; a página Agora destaca a próxima circulação confirmada.
- O Caderno mantém as datas originais de publicação de seus ensaios e apresenta o arquivo como arquivo, não como notícias recentes.

## Decisões técnicas

- HTML estático completo: leitura e navegação funcionam sem JavaScript.
- Uma folha de estilos e um menu progressivamente aprimorado.
- Fontes Bebas Neue, Libre Baskerville e Noto Serif SC hospedadas localmente, com licenças OFL incluídas.
- Imagens WebP, dimensões explícitas e carregamento adiado fora do destaque.
- Navegação por teclado, link para pular ao conteúdo, preferência de movimento reduzido e impressão.
- Canonical, hreflang, Open Graph, JSON-LD e sitemap gerados a partir das mesmas rotas.

Contato institucional: contato@foscolo.com.br.

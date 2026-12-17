# busca-biblioteca — branch `generalizada` (escopo configurável)

Versão generalizada da abordagem do Inventário de APIs do município: a
lógica de busca é a mesma, mas o **escopo/assunto é configurável** em
`config.json`, para buscar referências sobre qualquer outro tema sem
editar o código. A versão da abordagem atual (APIs do município) fica na
branch `main`.

Projeto de catalogação dos serviços de API da Prefeitura Municipal de Porto
Alegre (PMPA), para numerar quantas APIs a Procempa fornece para a Prefeitura,
com fonte e data de cada achado. Inclui a biblioteca de referências sobre
métodos de inventário/varredura ética de APIs.

**Regra central:** só entra no inventário o que está público e foi
publicado/declarado para acesso público. Sistemas fechados são registrados,
nunca testados. Detalhes em `CONTEXTO.md`.

## Arquivos

- `CONTEXTO.md` — objetivo, escopo, diretrizes de ética/segurança/LGPD/penal,
  método, abordagem sistemática da biblioteca de referências, limitações e
  roadmap (Python para atualizar o inventário é a última etapa).
- `config.json` — **onde mudar o escopo**: `tema`, `termos` (multilíngues),
  `fontes` (`crossref`/`openalex`), `limite_por_termo_fonte`, `saida`,
  `pausa_segundos`, `user_agent`. Vem preenchido com o assunto atual
  (inventário de APIs); troque os valores para outro assunto.
- `config.exemplo-outro-assunto.json` — exemplo pronto de outro tema
  (dados abertos municipais), para copiar e adaptar.
- `buscar_referencias.py` — lógica (só biblioteca padrão): lê o config,
  consulta Crossref/OpenAlex e gera o CSV. Não precisa editar para trocar
  de assunto.
- `referencias.csv` — tabela de referências gerada: número, título, ano,
  objetivo (resumo do abstract), fonte, link e idioma. Só metadados e links;
  nenhum PDF protegido é baixado.

## Como usar

Requer Python 3.9+ (sem dependências externas).

```bash
# testes unitários
python3 buscar_referencias.py --testes

# coleta do assunto configurado em config.json
python3 buscar_referencias.py

# outro assunto: copie o exemplo, edite tema/termos/saida e rode
cp config.exemplo-outro-assunto.json config-meu-tema.json
python3 buscar_referencias.py --config config-meu-tema.json

# sobrescrever pontualmente sem mexer no config
python3 buscar_referencias.py --limite 3 --termos "open data" "dados abertos"
```

### Como trocar de assunto (passo a passo)

1. Abra `config.json` (ou copie `config.exemplo-outro-assunto.json`).
2. Mude `tema` (descrição), `termos` (lista multilíngue do novo assunto),
   `saida` (nome do CSV) e, se quiser, `fontes`/`limite_por_termo_fonte`.
3. Rode `python3 buscar_referencias.py` (ou com `--config <arquivo>`).
   Nenhuma linha de `buscar_referencias.py` precisa mudar.

A coleta respeita rate limit (pausa de 1 segundo entre requisições,
User-Agent identificado) e registra o andamento em `buscar-referencias.log`.

## Ética e limites

- Somente fontes públicas e documentação oficial; sem acesso não autorizado,
  sem burlar autenticação, sem explorar vulnerabilidade, sem dado pessoal.
- Exposto sem declaração de acesso público: só metadado, sem testar
  comunicação; na dúvida legal, flag "exposta — dúvida legal, não explorada".
- Referências bibliográficas: só metadados e links, sem baixar nem
  redistribuir PDFs protegidos por direitos autorais.

Documento de conduta, não parecer jurídico. Ver `CONTEXTO.md`.

## Branches

- `main` — versão da abordagem atual: inventário de APIs do município
  (Porto Alegre), com os termos multilíngues e o contexto atuais embutidos
  em `buscar_referencias.py` (lista `TERMOS` no topo do arquivo) e em
  `CONTEXTO.md`. Para mudar o assunto nesta branch, edita-se a lista
  `TERMOS` ou usam-se `--termos` na linha de comando.
- `generalizada` — versão generalizada: o escopo/assunto fica em
  `config.json` (tema, termos, fontes, limite, saída); para buscar sobre
  outro assunto, muda-se só o `config.json`, sem editar a lógica.
  Trocar de branch: `git checkout generalizada` / `git checkout main`.

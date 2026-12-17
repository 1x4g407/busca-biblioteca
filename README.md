# Inventário de APIs do município — Porto Alegre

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
- `buscar_referencias.py` — código Python (só biblioteca padrão) que consulta
  as APIs públicas do Crossref e do OpenAlex por termos multilíngues de
  inventário/descoberta/segurança de APIs e gera `referencias.csv`.
- `referencias.csv` — tabela de referências gerada: número, título, ano,
  objetivo (resumo do abstract), fonte, link e idioma. Só metadados e links;
  nenhum PDF protegido é baixado.

## Como usar

Requer Python 3.9+ (sem dependências externas).

```bash
# testes unitários
python3 buscar_referencias.py --testes

# coleta completa (12 termos multilíngues, 10 resultados por termo/fonte)
python3 buscar_referencias.py

# coleta curta, para conferir
python3 buscar_referencias.py --limite 3

# termos próprios
python3 buscar_referencias.py --termos "API inventory" "shadow API"
```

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

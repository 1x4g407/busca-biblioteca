# CONTEXTO — Inventário de APIs do município (Porto Alegre)

Documento de contexto do projeto, para ser reutilizado em novas sessões de trabalho
(com assistentes de IA ou com a equipe). Resume objetivo, diretrizes, método e
roadmap. Não é parecer jurídico.

## 1. Objetivo

Formar um **catálogo/inventário dos serviços de API da Prefeitura Municipal de
Porto Alegre (PMPA)** e numerar quantas APIs a **Procempa** fornece para a
Prefeitura, com fonte e data de cada achado.

Referência divulgada: **cerca de 200** APIs/serviços. Ressalva registrada:
nem a própria Procempa necessariamente tem esse inventário correto e atualizado
— muita coisa pode ter sido ativada, desativada ou arquivada. O ~200 é número
de referência sem inventário confirmado, **não é meta a bater**; o total
conferido item a item pode ficar abaixo ou acima dele.

## 2. Escopo

- Subdomínios da Prefeitura, secretarias e autarquias.
- Frentes críticas: Saúde (comunicação com SUS), Educação (agendamento/
  matrículas), Fazenda (IPTU, SIGEF — implantado pela Indra, não é da
  Procempa), PGM, DLC/licitações (GMAT/SCM/RM tipos 1, 2, 3, 4 e 6; API
  interna NovoREM → SIGEF), EPTC, DetranRS, DMAE, DMLU, Portal da
  Transparência, SMAMUS, SMAP (Ergon, RH 24 Horas), PREVIMPA, 156Web e
  API entre WhatsApp, website e bancos de dados.
- Integrações **entre todas as APIs/sistemas do município entre si**
  (mapa origem → destino) e integrações federativas (Receita Federal ×
  município, Receita Estadual/SEFAZ-RS × município).
- O que não for possível completar também é anotado, em tabela própria
  ("Planilha do que não foi possível completar"), com colunas: Empresa,
  Faz o quê (serviço), Acesso (público ou fechado/protegido), Não foi
  possível completar porque… e Parte legal.

## 3. Diretrizes de ética, segurança, LGPD e parte penal

Regra central: **só entra no inventário o que está público na internet e foi
publicado/declarado para acesso público**. Exposto por engano não é autorizado.

- Somente fontes públicas, documentação oficial e endpoints públicos
  documentados.
- **Proibido**: acesso não autorizado, burlar autenticação, usar credencial
  vazada, adivinhar endereço, explorar vulnerabilidade, varredura de portas/
  pentest, coleta em massa, coletar dado pessoal ou de contribuinte.
- Respeitar `robots.txt`, termos de uso e limites de requisição; um GET de
  leitura por serviço verificado, com pausa.
- Registrar fonte e data de cada achado (rastreabilidade).
- Qualquer teste além de leitura pública só com autorização formal.
- **Exposto sem declaração de acesso público**: pode-se ler metadado público,
  **sem testar comunicação**. Na dúvida sobre a legalidade, **não explorar**:
  anotar na tabela com a flag **"exposta — dúvida legal, não explorada"**,
  registrando onde foi achada (domínio/fonte) e a data. Protocolo de exposição
  indevida: parar, não copiar conteúdo, comunicar por canal oficial.
- **LGPD**: o inventário guarda só metadado do serviço, nunca dado pessoal.
- **Parte penal e normas correlatas** (referência de conduta): Código Penal
  art. 154-A (redação da Lei nº 14.155/2021) e art. 266; Marco Civil da
  Internet; Lei de Acesso à Informação (LAI/e-SIC) como caminho formal para o
  que não é público; Decreto Municipal nº 20.315/2019 (dados abertos de Porto
  Alegre).

## 4. Método da varredura do inventário

1. Levantar fontes públicas oficiais (portais, dados abertos/CKAN, DOPA,
   documentos de planejamento como PDTI, manuais de secretarias).
2. Para cada serviço: registrar nome, órgão, fornecedor/empresa (só quando a
   fonte confirma; senão "a confirmar"), o que faz, acesso (público verificado,
   a investigar, restrito/fechado, exposta — dúvida legal), fonte e data.
3. Sistemas fechados são **registrados, nunca testados**.
4. Contadores sempre com quebra por status; nunca inflar número sem fonte.
5. Atualização periódica com teste silencioso dos endpoints públicos
   verificados (um GET de leitura por serviço, com pausa).

## 5. Abordagem sistemática da biblioteca de referências

Além do inventário em si, o projeto mantém uma **biblioteca de referências**
sobre como institutos de segurança, universidades, empresas (inclusive de
antivírus/segurança) e especialistas fazem exploração/varredura ética de APIs
e inventário de APIs — para fundamentar o método.

Abordagem sistemática de revisão:

- **Fontes**: artigos científicos, relatórios de institutos de segurança,
  universidades, empresas de segurança/antivírus, organismos de padronização
  (ex.: OWASP, NIST) e especialistas reconhecidos.
- **Todas as línguas**: buscar também em inglês, alemão, espanhol, francês e
  outras línguas, não só português (ex.: Estados Unidos, Alemanha e demais
  países com produção relevante).
- **Termos de busca multilíngues** (exemplos): "API inventory", "API
  discovery", "API security", "shadow API", "API governance", "inventário de
  APIs", "descoberta de APIs", "segurança de APIs", "API-Inventar",
  "API-Sicherheit", "inventario de API", "seguridad de API".
- **Registro item a item** em tabela clicável (`referencias.csv`), com:
  número do item, título (completo ou parcial), ano, objetivo do estudo
  (resumo do abstract), fonte, link e idioma.
- **Só metadados e links**: não baixar nem redistribuir PDFs protegidos por
  direitos autorais; guardar a referência e o link para a fonte.
- **Fontes bibliográficas públicas** para a coleta automatizada: APIs públicas
  do **Crossref** e do **OpenAlex**, respeitando rate limit (pausas entre
  requisições, User-Agent identificado, poucos resultados por consulta).
- Critério de inclusão: tratar de método de inventário/descoberta/governança/
  segurança de APIs; registrar também o que foi descartado e por quê, quando
  relevante.

O código `buscar_referencias.py` (neste repositório) automatiza a coleta de
metadados nessas fontes e gera/atualiza `referencias.csv`.

## 6. Limitações

- Fontes públicas não revelam sistemas fechados nem integrações internas não
  documentadas; esses itens ficam como "restrito" ou "a investigar".
- O número de referência (~200) não tem inventário confirmado por trás.
- Fornecedor/empresa só é nomeado quando fonte pública confirma.
- A biblioteca de referências depende da cobertura de Crossref/OpenAlex;
  relatórios de empresas e normas (OWASP/NIST) podem exigir inclusão manual.

## 7. Roadmap

1. Diretrizes de ética/segurança/LGPD/penal definidas e validadas. ✔
2. Space "Inventário de APIs do município" com catálogo, mapa de integrações,
   planilha do que não foi possível completar e biblioteca de referências. ✔
3. Listar item a item, com calma, conferindo o número de referência.
4. Consolidar e validar o inventário.
5. **Por último**: código Python em repositório para refazer/atualizar o
   inventário periodicamente (este pacote é o início dessa etapa, começando
   pela biblioteca de referências).

## 8. Convenções

- Ao se referir a um objeto que é arquivo, escrever o nome com a
  extensão/formato (ex.: `referencias.csv`, `buscar_referencias.py`).
- Títulos de gráficos/painéis: frase descritiva, nunca interpretativa.
- Estatísticas ordenadas pelo maior número primeiro.
- Comunicação em português, direta.


## Branch `generalizada` — escopo configurável

Esta branch generaliza a abordagem: o assunto da busca bibliográfica não
fica mais embutido no código. **Onde mudar:** `config.json`, nos campos
`tema`, `termos` (multilíngues), `fontes`, `limite_por_termo_fonte`,
`saida`, `pausa_segundos` e `user_agent`. Exemplo de outro assunto em
`config.exemplo-outro-assunto.json`; uso com
`python3 buscar_referencias.py --config <arquivo>`. A branch `main` guarda
a versão da abordagem atual (Inventário de APIs do município, termos e
contexto atuais). As diretrizes de ética/segurança/LGPD/penal deste
documento valem para qualquer assunto buscado: só metadados e links de
fontes públicas, sem baixar PDFs protegidos, respeitando rate limit.

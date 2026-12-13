# Projeto Avaliativo — Análise de Vendas no Varejo

**Aluna:** Maria Victoria Gaggi  
**Curso:** Análise de Dados com Python  
**Turma:** T8  
**Módulo:** 1 — Semana 14  

## 1. Contextualização e objetivos

Empresas de varejo gerenciam diariamente grandes volumes de dados
relacionados a vendas, produtos, lojas e categorias. Entretanto,
esses dados nem sempre estão preparados para análises de negócio.

Este projeto tem como objetivo desenvolver um pipeline de dados
utilizando Python, PostgreSQL e a arquitetura Medallion,
transformando dados brutos em informações estruturadas,
consistentes e reproduzíveis.

### Objetivos específicos

- Automatizar a extração dos dados do Kaggle.
- Preservar os registros originais dentro do escopo definido.
- Realizar a limpeza e a transformação dos dados.
- Garantir a integridade do modelo relacional.
- Construir indicadores de desempenho comercial.
- Responder perguntas de negócio utilizando SQL e gráficos.
- Garantir a rastreabilidade das transformações realizadas.

## 2. Fonte e escopo dos dados

A fonte utilizada é a competição
[Predict Future Sales — Kaggle](https://www.kaggle.com/competitions/competitive-data-science-predict-future-sales).

A base original contém registros de janeiro de 2013 a outubro
de 2015.

Para este projeto, foram considerados os registros de vendas
entre janeiro e dezembro de 2013, correspondentes aos valores
de `date_block_num` entre 0 e 11.

A filtragem é realizada durante a etapa de extração.

| Arquivo | Descrição |
| --- | --- |
| sales_train.csv | Registros diários de vendas por loja e item |
| items.csv | Cadastro de itens e suas categorias |
| item_categories.csv | Cadastro de categorias |
| shops.csv | Cadastro de lojas |

Os cadastros de lojas, itens e categorias são carregados
integralmente.

## 3. Tecnologias utilizadas

| Tecnologia | Finalidade |
| --- | --- |
| Python | Desenvolvimento do pipeline |
| PostgreSQL | Armazenamento, modelagem e consultas SQL |
| Pandas | Manipulação e análise dos dados |
| Psycopg2 | Comunicação entre Python e PostgreSQL |
| KaggleHub | Download automatizado dos arquivos |
| Python-dotenv | Gerenciamento de variáveis de ambiente |
| Matplotlib | Visualização dos resultados |
| Jupyter Notebook | Análise exploratória e documentação |
| Google Colab | Ambiente de desenvolvimento e execução |
| Git e GitHub | Controle de versão |

## 4. Arquitetura Medallion

O pipeline foi organizado em três camadas: Raw, Silver e Gold.

```mermaid
flowchart TD
    A["Kaggle - Predict Future Sales"]
    B["Arquivos CSV"]
    C["1_extrair.py"]
    D["RAW - Dados originais"]
    E["2_transformar.py"]
    F["SILVER - Dados tratados"]
    G["3_analise.ipynb"]
    H["GOLD - Tabela agregada e VIEW"]
    I["Indicadores, tabelas e gráficos"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    G --> I
    H --> I

    style D fill:#CD7F32,color:#ffffff
    style F fill:#C0C0C0,color:#222222
    style H fill:#FFD700,color:#222222
```

### 4.1. Camada Raw

Responsável pela preservação dos dados originais dentro
do escopo do projeto.

Características:

- Download automatizado utilizando KaggleHub.
- Leitura dos arquivos em lotes de 5.000 registros.
- Filtragem das vendas pelos blocos mensais de 0 a 11.
- Preservação dos nomes e formatos originais das colunas.
- Armazenamento das colunas como TEXT.
- Ausência de restrições de chave primária e estrangeira.
- Recarga transacional dos dados.

Tabelas:

- `raw_categories`
- `raw_shops`
- `raw_items`
- `raw_sales`

### 4.2. Camada Silver

Responsável pela transformação, limpeza, tipagem e
modelagem relacional dos dados.

Características:

- Conversão dos tipos de dados.
- Tratamento de registros inconsistentes.
- Remoção de duplicidades incompatíveis com as chaves.
- Preservação das devoluções e ajustes válidos.
- Cálculo da receita por registro.
- Aplicação de restrições de integridade.
- Carga transacional respeitando as dependências das tabelas.

Tabelas:

- `silver_categories`
- `silver_shops`
- `silver_items`
- `silver_sales`

### 4.3. Camada Gold

Responsável pela disponibilização de indicadores
e informações para análise de negócio.

| Objeto | Granularidade | Indicadores |
| --- | --- | --- |
| gold_sales_monthly_shop | Uma linha por mês e loja | Receita líquida, unidades líquidas e itens distintos |
| vw_gold_category_performance | Uma linha por categoria com movimentação | Receita líquida, unidades líquidas, devoluções e preço médio |

O notebook de análise também realiza consultas diretamente
sobre as tabelas Silver quando necessário.

## 5. Estrutura do repositório

```text
ProjetoAvaliativo_MariaVictoriaGaggi_T8/
├── src/
│   ├── config.py
│   ├── banco.py
│   ├── 1_extrair.py
│   └── 2_transformar.py
├── sql/
│   └── 0_criar_banco.sql
├── notebooks/
│   ├── 3_analise.ipynb
│   └── 4_execucao_colab.ipynb
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

O diretório `data/raw/` é utilizado durante a execução
para armazenar os arquivos baixados do Kaggle.

Os dados brutos, as credenciais e os arquivos temporários
não são versionados.

### Responsabilidade dos arquivos

| Arquivo | Responsabilidade |
| --- | --- |
| config.py | Configurações, variáveis de ambiente e constantes |
| banco.py | Conexão PostgreSQL, consultas e inserções em lote |
| 0_criar_banco.sql | Criação do banco e das tabelas Raw e Silver |
| 1_extrair.py | Download, leitura e carga dos dados Raw |
| 2_transformar.py | Transformação e carga dos dados Silver |
| 3_analise.ipynb | Criação da camada Gold, validações e análises |
| 4_execucao_colab.ipynb | Execução completa do pipeline no Google Colab |
| .env.example | Modelo das variáveis de ambiente |
| .gitignore | Exclusão de arquivos sensíveis e temporários |
| requirements.txt | Dependências Python |
| README.md | Documentação do projeto |

## 6. Modelagem relacional

A camada Silver utiliza um modelo relacional composto
por quatro tabelas.

```mermaid
erDiagram
    silver_categories ||--o{ silver_items : classifica
    silver_items ||--o{ silver_sales : possui
    silver_shops ||--o{ silver_sales : registra

    silver_categories {
        INTEGER item_category_id PK
        VARCHAR item_category_name UK
    }

    silver_shops {
        INTEGER shop_id PK
        VARCHAR shop_name UK
    }

    silver_items {
        INTEGER item_id PK
        VARCHAR item_name
        INTEGER item_category_id FK
    }

    silver_sales {
        BIGSERIAL id_venda PK
        DATE data_venda
        INTEGER date_block_num
        INTEGER shop_id FK
        INTEGER item_id FK
        NUMERIC item_price
        NUMERIC item_cnt_day
        NUMERIC receita_linha
    }
```

### Dicionário de dados

#### silver_categories

| Coluna | Tipo | Restrições |
| --- | --- | --- |
| item_category_id | INTEGER | PK, NOT NULL |
| item_category_name | VARCHAR(255) | NOT NULL, UNIQUE |

#### silver_shops

| Coluna | Tipo | Restrições |
| --- | --- | --- |
| shop_id | INTEGER | PK, NOT NULL |
| shop_name | VARCHAR(255) | NOT NULL, UNIQUE |

#### silver_items

| Coluna | Tipo | Restrições |
| --- | --- | --- |
| item_id | INTEGER | PK, NOT NULL |
| item_name | VARCHAR(255) | NOT NULL, CHECK de nome não vazio |
| item_category_id | INTEGER | FK, NOT NULL |

#### silver_sales

| Coluna | Tipo | Restrições |
| --- | --- | --- |
| id_venda | BIGSERIAL | PK |
| data_venda | DATE | NOT NULL |
| date_block_num | INTEGER | NOT NULL, CHECK entre 0 e 11 |
| shop_id | INTEGER | FK, NOT NULL |
| item_id | INTEGER | FK, NOT NULL |
| item_price | NUMERIC(12,2) | NOT NULL, CHECK maior ou igual a zero |
| item_cnt_day | NUMERIC(10,3) | NOT NULL |
| receita_linha | NUMERIC(14,2) | Valor calculado na transformação |

A tabela `silver_sales` possui também uma restrição UNIQUE
composta pelas colunas:

```sql
UNIQUE (data_venda, shop_id, item_id)
```

A ordem de carga respeita as dependências referenciais:

```text
Categorias → Lojas → Itens → Vendas
```

## 7. Extração e transformação dos dados

### 7.1. Extração

A extração utiliza `kagglehub.competition_download`
para obter os arquivos da competição.

Os arquivos são lidos utilizando Pandas, com preservação
dos valores textuais e processamento em chunks de
5.000 registros.

Para as vendas, são selecionados exclusivamente os registros
com `date_block_num` entre 0 e 11.

### 7.2. Conversões e tratamentos

| Campo ou condição | Tratamento aplicado |
| --- | --- |
| date | Conversão de DD.MM.YYYY para DATE |
| Identificadores | Conversão para INTEGER |
| date_block_num | Conversão para INTEGER |
| item_price | Conversão para NUMERIC(12,2) |
| item_cnt_day | Conversão para NUMERIC(10,3) |
| receita_linha | Multiplicação do preço pela quantidade |
| Nomes | Remoção de espaços excedentes nas extremidades |
| Preço negativo | Exclusão do registro inconsistente |
| Quantidade negativa | Preservação de devoluções e ajustes |
| Duplicidades | Tratamento conforme a chave de negócio |

A receita por registro é calculada pela expressão:

```text
receita_linha = item_price × item_cnt_day
```

As operações monetárias utilizam Decimal, com arredondamento
ROUND_HALF_UP para as precisões definidas no modelo.

Os caracteres originais dos nomes, incluindo o alfabeto
cirílico, são preservados no banco de dados.

Os nomes em português utilizados nas visualizações são
rótulos de apresentação e não alteram os registros originais.

### 7.3. Tratamento de preços inconsistentes

Foi identificado um registro com preço negativo de -1,00.

Como não foi possível determinar com segurança o preço
correto, optou-se pela exclusão desse registro da camada
Silver, mantendo-o preservado na camada Raw.

Valores positivos extremos foram investigados e preservados,
pois não havia evidência suficiente para classificá-los
como erros.

### 7.4. Tratamento de duplicidades

Foram identificados 11 grupos de registros duplicados
considerando a chave de negócio:

- Data da venda.
- Identificador da loja.
- Identificador do item.

Dos 11 grupos:

- Um grupo apresentava registros equivalentes.
- Dez grupos apresentavam divergências de valores.

Para atender à restrição UNIQUE, foi adotada a seguinte
ordem de prioridade:

1. Preservar registros de devolução quando existentes.
2. Priorizar o registro com maior quantidade.
3. Em caso de empate, priorizar o maior preço.

Essa regra constitui uma decisão metodológica do projeto,
pois a fonte não possui um identificador individual de
transação que permita confirmar qual registro é o correto.

Os registros originais permanecem disponíveis na camada Raw
para auditoria.

### 7.5. Tratamento de devoluções

Valores negativos de `item_cnt_day` representam devoluções
ou ajustes e não foram considerados automaticamente erros.

Esses registros foram preservados e considerados no cálculo
da receita líquida e das unidades líquidas.

Para medir o volume de devoluções, utiliza-se o valor absoluto
das quantidades negativas.

## 8. Qualidade e validação dos dados

Foram realizadas validações de completude, consistência,
integridade referencial, unicidade e reconciliação dos
indicadores entre as camadas.

### 8.1. Reconciliação Raw e Silver

| Tabela | Raw | Silver | Diferença |
| --- | ---: | ---: | ---: |
| Categorias | 84 | 84 | 0 |
| Lojas | 60 | 60 | 0 |
| Itens | 22.170 | 22.170 | 0 |
| Vendas | 1.267.562 | 1.267.550 | -12 |
| Total | 1.289.876 | 1.289.864 | -12 |

A diferença de 12 registros corresponde a:

- Um registro com preço negativo.
- Um registro duplicado equivalente.
- Dez registros excedentes em grupos divergentes.

### 8.2. Validações realizadas

| Controle | Resultado |
| --- | --- |
| Comparação integral entre CSV e Raw | Sem divergências |
| Quantidade de registros por tabela | Conforme esperado |
| Conversão dos tipos de dados | Validada |
| Integridade referencial | Nenhum registro órfão |
| Duplicidades nas chaves | Nenhuma na Silver |
| Preços negativos na Silver | Nenhum |
| Preservação das devoluções | Validada |
| Cálculo da receita por registro | Sem divergências |
| Datas fora do período | Nenhuma |
| Consistência dos blocos mensais | Validada |
| Reexecução da carga Raw | Contagens preservadas |
| Reexecução da carga Silver | Conteúdo de negócio preservado |

A validação da reexecução Silver utilizou contagens
e assinaturas MD5 do conteúdo das tabelas, desconsiderando
o identificador artificial das vendas.

### 8.3. Impacto das transformações

| Indicador | Raw | Silver | Diferença |
| --- | ---: | ---: | ---: |
| Registros de vendas | 1.267.562 | 1.267.550 | -12 |
| Unidades líquidas | 1.562.733 | 1.562.721 | -12 |
| Receita líquida | 1.217.524.733,98 | 1.217.518.229,70 | -6.504,28 |

A diferença na receita foi reconciliada considerando:

| Tratamento | Impacto na receita |
| --- | ---: |
| Exclusão do preço negativo | +1,00 |
| Tratamento de duplicidades | -6.517,00 |
| Arredondamento decimal | +11,72 |
| Total | -6.504,28 |

O impacto relativo das transformações sobre cada um
dos três indicadores foi inferior a 0,001%.

Foram preservados:

- 3.071 registros com quantidade negativa.
- 3.164 unidades devolvidas ou ajustadas.
- Receita associada de -3.618.735,90.

### 8.4. Validação da camada Gold

| Objeto | Registros |
| --- | ---: |
| gold_sales_monthly_shop | 547 |
| vw_gold_category_performance | 70 |

A tabela agregada contempla 12 meses e 52 lojas
com movimentação no período.

A VIEW contempla 70 categorias com movimentação.

Os oito estabelecimentos e as 14 categorias sem movimentação
permanecem disponíveis nos respectivos cadastros Silver.

As agregações foram comparadas com consultas independentes
sobre a camada Silver, sem divergências nos indicadores
validados.

| Indicador | Resultado |
| --- | ---: |
| Receita líquida | 1.217.518.229,70 |
| Unidades líquidas | 1.562.721 |
| Unidades devolvidas | 3.164 |

### 8.5. Validação de reprodutibilidade

O pipeline completo foi executado em um ambiente independente
do Google Colab, utilizando o repositório público e sem depender
dos dados ou das configurações do ambiente de desenvolvimento.

| Validação | Resultado |
| --- | --- |
| Configuração do ambiente | OK |
| Criação do banco e das tabelas | OK |
| Extração e carga Raw | OK |
| Transformação e carga Silver | OK |
| Construção da camada Gold | OK |
| Perguntas de negócio | 6 de 6 |
| Visualização dos gráficos | 6 de 6 |
| Indicadores de referência | 17 de 17 |
| Divergências nos indicadores | 0 |

A autenticação do Kaggle foi ajustada para disponibilizar
o token aos subprocessos Python.

A solução foi validada com sucesso, sem necessidade de
alterações nos scripts de extração, transformação ou análise.

## 9. Configuração e execução

O projeto foi desenvolvido e validado no Google Colab,
utilizando PostgreSQL instalado no ambiente de execução.

Também pode ser configurado em um ambiente local com
Python e PostgreSQL, mediante os ajustes necessários
de instalação e configuração.

O projeto oferece duas alternativas de execução:

- **Execução no Google Colab (recomendada):**
  utilizar o notebook apresentado na seção 9.10,
  que automatiza a configuração e a execução do pipeline.
- **Execução manual:** seguir as instruções das seções
  9.1 a 9.9 em um ambiente previamente configurado.

Os comandos Bash apresentados na execução manual
devem ser executados em um terminal compatível.

### 9.1. Obter o repositório

```bash
git clone https://github.com/vickygaggi/ProjetoAvaliativo_MariaVictoriaGaggi_T8.git
cd ProjetoAvaliativo_MariaVictoriaGaggi_T8
```

### 9.2. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 9.3. Configurar o PostgreSQL

Caso seja necessário instalar o PostgreSQL em um ambiente Linux baseado em Debian ou Ubuntu, executar os seguintes comandos com permissões administrativas:

```bash
apt-get update
apt-get install -y postgresql
service postgresql start
pg_isready
```

Em ambiente local, utilizar uma instalação PostgreSQL
previamente configurada e em execução.

### 9.4. Configurar as variáveis de ambiente

Criar o arquivo `.env` a partir de `.env.example`.

```bash
cp .env.example .env
```

Preencher as variáveis:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=varejo_db
DB_USER=varejo_user
DB_PASSWORD=
```

Definir uma senha própria para DB_PASSWORD.

O arquivo `.env` não deve ser publicado no GitHub.

Antes de executar o script SQL, criar o usuário
`varejo_user` no PostgreSQL utilizando uma conta
administrativa.

Em um terminal Linux com as permissões necessárias:

```bash
runuser -u postgres -- psql -d postgres
```

No console PostgreSQL:

```sql
CREATE ROLE varejo_user WITH LOGIN;
```

Caso o usuário já exista, não é necessário recriá-lo.

Definir a senha utilizando o comando interativo:

```text
\password varejo_user
```

Informar a mesma senha configurada no arquivo `.env`.

Para sair do console:

```text
\q
```

### 9.5. Autenticação no Kaggle

É necessário possuir uma conta no Kaggle e aceitar
as regras da competição
[Predict Future Sales](https://www.kaggle.com/competitions/competitive-data-science-predict-future-sales).

Acesse as [configurações da conta Kaggle](https://www.kaggle.com/settings)
e gere um token de API.

#### Autenticação para execução manual

Em um terminal Bash, informar o token de forma oculta:

```bash
read -rs -p "Informe seu token de API do Kaggle: " KAGGLE_API_TOKEN
export KAGGLE_API_TOKEN
echo
```

Executar o script de extração na mesma sessão do terminal.

#### Autenticação no Google Colab

O notebook de execução utiliza:

```python
import os
from getpass import getpass

os.environ["KAGGLE_API_TOKEN"] = getpass(
    "Informe seu token de API do Kaggle: "
).strip()

assert os.environ["KAGGLE_API_TOKEN"], "Token não informado."
```

A variável de ambiente permite disponibilizar o token
aos subprocessos Python responsáveis pela extração.

Utilizar sempre as próprias credenciais.

Nenhuma credencial pessoal deve ser inserida diretamente
no código-fonte ou publicada no repositório.

### 9.6. Criar o banco e as tabelas

Executar o arquivo `sql/0_criar_banco.sql` com um usuário
administrativo do PostgreSQL.

Em um terminal Linux, a partir da raiz do projeto e com as permissões necessárias:

```bash
runuser -u postgres -- psql -v ON_ERROR_STOP=1 -d postgres < sql/0_criar_banco.sql
```

Em ambiente local, utilizar o cliente psql com um usuário
que possua as permissões administrativas necessárias.

### 9.7. Executar a extração

A partir da raiz do projeto:

```bash
python src/1_extrair.py
```

O script realiza o download dos arquivos e a carga
das tabelas Raw.

### 9.8. Executar a transformação

```bash
python src/2_transformar.py
```

O script realiza os tratamentos definidos e a carga
das tabelas Silver.

### 9.9. Executar a análise

Abrir o notebook:

[notebooks/3_analise.ipynb](notebooks/3_analise.ipynb)

Em ambiente Jupyter local:

```bash
jupyter notebook notebooks/3_analise.ipynb
```

Executar todas as células na ordem apresentada.

O notebook utiliza a camada Silver previamente carregada
para criar os objetos Gold, validar os indicadores e
responder às perguntas de negócio.

O notebook foi validado com 23 células de código
executadas, seis gráficos gerados e nenhum erro de execução.

### 9.10. Execução no Google Colab

Para reproduzir o projeto em um ambiente independente,
utilize o notebook de execução:

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/vickygaggi/ProjetoAvaliativo_MariaVictoriaGaggi_T8/blob/main/notebooks/4_execucao_colab.ipynb)

Arquivo:
[notebooks/4_execucao_colab.ipynb](notebooks/4_execucao_colab.ipynb).

Instruções:

1. Abrir o notebook no Google Colab.
2. Utilizar um ambiente de execução com CPU.
3. Executar todas as células na ordem apresentada.
4. Informar o próprio token do Kaggle quando solicitado.
5. Aguardar a conclusão das etapas Raw, Silver e Gold.
6. Conferir as análises, os gráficos e os indicadores finais.

O notebook automatiza:

- Clonagem do repositório público.
- Instalação das dependências Python.
- Instalação e configuração do PostgreSQL.
- Configuração das credenciais locais do banco.
- Criação do banco de dados e das tabelas.
- Extração e carga da camada Raw.
- Transformação e carga da camada Silver.
- Execução do notebook de análise e construção da camada Gold.
- Validação dos 17 indicadores de referência.

A execução não realiza commits, merges ou pushes
e não requer credenciais do GitHub.

Os dados e o banco de dados permanecem no ambiente
temporário do Google Colab.

### Ordem de execução

```text
1. Configurar o ambiente e as credenciais
2. Executar 0_criar_banco.sql
3. Executar 1_extrair.py
4. Executar 2_transformar.py
5. Executar 3_analise.ipynb
```

No Google Colab, o ambiente e o banco de dados são
temporários. Uma nova sessão pode exigir a reinstalação
das dependências e a reconstrução do pipeline.

## 10. Análise de negócio

As seis perguntas propostas foram respondidas utilizando
consultas SQL, tabelas de resultados, gráficos e
interpretações analíticas.

Os valores monetários são apresentados sem símbolo de moeda,
pois a unidade monetária não está explicitamente identificada
nos arquivos utilizados.

### 10.1. Quais são as cinco lojas com maior receita líquida?

| Posição | ID | Loja | Receita líquida |
| ---: | ---: | --- | ---: |
| 1 | 31 | Moscou - Shopping Semenovsky | 87.799.402,18 |
| 2 | 25 | Moscou - Shopping Atrium | 75.551.358,33 |
| 3 | 54 | Khimki - Shopping Mega | 64.014.082,41 |
| 4 | 28 | Moscou - Shopping Mega Teply Stan II | 56.012.936,42 |
| 5 | 42 | São Petersburgo - Shopping Nevsky Center | 48.247.353,13 |

A loja 31 apresentou a maior receita líquida, representando
aproximadamente 7,21% da receita total.

As cinco primeiras lojas concentram aproximadamente
27,24% da receita do período.

Três das cinco lojas estão identificadas como estabelecimentos
de Moscou, indicando uma concentração relevante nessa cidade
entre as líderes do ranking.

### 10.2. Quais são os dez itens com maior quantidade líquida vendida?

| Posição | ID | Item | Unidades líquidas |
| ---: | ---: | --- | ---: |
| 1 | 20949 | Sacola branca 1C Interes | 63.748 |
| 2 | 2808 | Diablo III (PC) | 12.214 |
| 3 | 3732 | Grand Theft Auto V (PS3) | 11.981 |
| 4 | 3734 | Grand Theft Auto V (Xbox 360) | 7.649 |
| 5 | 16787 | The Last of Us (PS3) | 6.430 |
| 6 | 6738 | StarCraft II: Heart of the Swarm | 5.924 |
| 7 | 1830 | Battlefield 3 (PC) | 5.640 |
| 8 | 2445 | Crysis 3 (PC) | 5.330 |
| 9 | 3331 | FIFA 14 (PC) | 5.114 |
| 10 | 15044 | Metro: Last Light - Edição limitada | 4.988 |

O item 20949 liderou o ranking com 63.748 unidades líquidas,
aproximadamente 5,2 vezes a quantidade do segundo colocado.

Nove dos dez itens pertencem ao segmento de jogos eletrônicos,
demonstrando a relevância desse segmento no volume de vendas.

Os dez primeiros itens representam aproximadamente 8,26%
das unidades líquidas do período.

### 10.3. Qual mês apresentou a maior receita líquida?

Dezembro de 2013 apresentou a maior receita líquida:

| Indicador | Resultado |
| --- | ---: |
| Receita de dezembro | 207.570.064,43 |
| Participação na receita anual | 17,05% |
| Receita de maio, menor mês | 65.065.313,35 |
| Receita do último trimestre | 453.477.118,37 |
| Participação do último trimestre | 37,25% |

A receita de dezembro foi aproximadamente 3,19 vezes
superior à receita de maio.

O último trimestre apresentou uma concentração importante
da receita anual.

Esse comportamento pode estar associado a eventos comerciais
de final de ano, mas a base não permite confirmar suas causas
nem estabelecer um padrão sazonal recorrente.

### 10.4. Quais são as cinco categorias com maior receita líquida?

| Posição | ID | Categoria | Receita líquida |
| ---: | ---: | --- | ---: |
| 1 | 19 | Jogos - PS3 | 226.447.292,36 |
| 2 | 30 | Jogos para PC - Edições padrão | 120.704.786,42 |
| 3 | 23 | Jogos - Xbox 360 | 114.795.426,88 |
| 4 | 40 | Filmes - DVD | 86.999.447,40 |
| 5 | 12 | Consoles de videogame - PS4 | 78.609.457,18 |

A categoria Jogos - PS3 liderou o ranking, representando
aproximadamente 18,60% da receita líquida total.

As cinco primeiras categorias concentram aproximadamente
51,54% da receita do período.

Quatro dessas categorias estão relacionadas ao segmento
de jogos eletrônicos e consoles.

### 10.5. Qual loja comercializou a maior diversidade de itens distintos?

| Posição | ID | Loja | Itens distintos |
| ---: | ---: | --- | ---: |
| 1 | 54 | Khimki - Shopping Mega | 10.427 |
| 2 | 25 | Moscou - Shopping Atrium | 10.237 |
| 3 | 31 | Moscou - Shopping Semenovsky | 9.590 |

A loja 54 apresentou a maior diversidade de itens
comercializados, com 10.427 produtos distintos.

Foram considerados os itens com movimentações positivas
de venda durante o período.

A loja com maior diversidade não foi a líder de receita,
demonstrando que diversidade de produtos e desempenho
financeiro são indicadores diferentes.

A diversidade observada representa os itens efetivamente
vendidos, e não necessariamente todo o estoque ou catálogo
disponível em cada estabelecimento.

### 10.6. Quais categorias apresentaram o maior volume de devoluções?

| Posição | ID | Categoria | Unidades devolvidas |
| ---: | ---: | --- | ---: |
| 1 | 30 | Jogos para PC - Edições padrão | 442 |
| 2 | 19 | Jogos - PS3 | 388 |
| 3 | 37 | Filmes - Blu-ray | 372 |
| 4 | 40 | Filmes - DVD | 340 |
| 5 | 23 | Jogos - Xbox 360 | 211 |
| 6 | 55 | Música - CDs de produção local | 201 |
| 7 | 28 | Jogos para PC - Edições adicionais | 130 |
| 8 | 21 | Jogos - PSP | 120 |
| 9 | 38 | Filmes - Blu-ray 3D | 110 |
| 10 | 62 | Presentes - Gadgets, robôs e esportes | 83 |

A categoria Jogos para PC - Edições padrão apresentou
o maior volume de devoluções, com 442 unidades,
representando aproximadamente 13,97% do total.

As dez primeiras categorias concentram 75,76% das
unidades devolvidas.

Quatro das cinco categorias líderes de receita também
aparecem entre as categorias com maior volume de devoluções.

O volume absoluto de devoluções não representa uma taxa
de devolução. Categorias com maior volume de vendas podem
naturalmente apresentar mais devoluções.

### 10.7. Consultas e visualizações

As consultas SQL completas, tabelas, gráficos e
interpretações detalhadas estão disponíveis no notebook:

[3_analise.ipynb — Análise de negócio](notebooks/3_analise.ipynb)

Foram utilizadas visualizações de barras horizontais
para os rankings e um gráfico de linhas para a evolução
mensal da receita.

## 11. Limitações e melhorias futuras

### Limitações

- O escopo contempla somente o ano de 2013.
- A base não disponibiliza custos ou margens de lucro.
- A unidade monetária não está explicitamente identificada.
- Não existem informações sobre as causas das devoluções.
- Quantidades negativas podem representar devoluções ou ajustes.
- A ausência de identificadores individuais de transação
  limita o tratamento das duplicidades divergentes.
- A diversidade de itens vendidos não representa
  necessariamente a disponibilidade em estoque.
- Os rótulos traduzidos são utilizados apenas para apresentação.
- A transformação Silver utiliza leitura integral das tabelas
  Raw em memória, o que pode limitar a escalabilidade.

### Melhorias futuras

- Expandir a análise para os demais períodos disponíveis.
- Investigar padrões sazonais utilizando múltiplos anos.
- Calcular taxas de devolução por categoria, item e loja.
- Desenvolver indicadores adicionais de desempenho comercial.
- Otimizar o processamento Silver para volumes maiores.
- Automatizar os controles de qualidade e reconciliação.
- Desenvolver dashboards interativos.
- Implementar cargas incrementais.

## 12. Versionamento

O desenvolvimento foi realizado de forma incremental,
utilizando branches específicas para cada etapa.

| Branch | Finalidade |
| --- | --- |
| main | Versão consolidada do projeto |
| feature/configuracao | Configuração e estrutura do banco |
| feature/extracao-raw | Implementação da camada Raw |
| feature/transformacao-silver | Implementação da camada Silver |
| feature/analise-gold | Implementação da camada Gold |
| feature/documentacao | Documentação do projeto |

Os commits utilizam descrições semânticas e objetivas,
permitindo acompanhar a evolução do desenvolvimento.

As integrações foram realizadas preservando o histórico
das branches por meio de merges.

## 13. Conclusão

O projeto implementou um pipeline de dados utilizando
Python, PostgreSQL e a arquitetura Medallion.

A camada Raw preservou os registros originais dentro
do escopo definido.

A camada Silver disponibilizou dados tratados, tipados
e relacionados, com controles de integridade e qualidade.

A camada Gold disponibilizou indicadores agregados
e análises de desempenho comercial.

### Indicadores consolidados

| Indicador | Resultado |
| --- | ---: |
| Período analisado | Janeiro a dezembro de 2013 |
| Registros de vendas tratados | 1.267.550 |
| Lojas com movimentação | 52 |
| Categorias com movimentação | 70 |
| Receita líquida | 1.217.518.229,70 |
| Unidades líquidas | 1.562.721 |
| Unidades devolvidas | 3.164 |
| Perguntas de negócio respondidas | 6 |
| Visualizações gráficas | 6 |

Os resultados demonstram a importância da qualidade,
da integridade e da rastreabilidade dos dados para
a construção de informações confiáveis.

O pipeline permite reproduzir o processo de extração,
transformação e análise, preservando as decisões
metodológicas e as limitações identificadas.

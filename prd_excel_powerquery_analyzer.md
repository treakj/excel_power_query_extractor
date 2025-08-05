# PRD - Analisador de Conexões Power Query Excel

## 1. Visão Geral do Produto

### 1.1 Objetivo
Desenvolver uma ferramenta que analise arquivos Excel (.xlsx, .xlsm, .xlsb) para extrair, organizar e listar todas as conexões Power Query presentes, incluindo seus códigos M correspondentes, metadados de conexão e dependências entre queries.

### 1.2 Justificativa
Com base em pesquisas acadêmicas e documentação técnica, Power Query transformou-se na espinha dorsal do processamento de dados no Excel, permitindo importar, transformar, combinar e limpar dados de várias fontes sem necessidade de conhecimento avançado em programação. A capacidade de processar grandes volumes de dados e criar modelos avançados tornou-se um requisito na tomada de decisões baseada em dados.

### 1.3 Público-Alvo
- **Analistas de Dados**: Profissionais que precisam documentar e auditar conexões de dados
- **Administradores de TI**: Responsáveis por governança de dados e segurança
- **Desenvolvedores de BI**: Que trabalham com migração e otimização de queries
- **Auditores**: Que necessitam rastrear fontes de dados em planilhas corporativas

## 2. Fundamentação Técnica

### 2.1 Base Acadêmica e Técnica
Power Query utiliza a linguagem M para filtrar, combinar e realizar mashup de dados de uma ou mais fontes suportadas. M é uma linguagem de mashup funcional, similar ao F#, descrita pela Microsoft como "majoritariamente pura, de alta ordem, dinamicamente tipada, parcialmente lazy".

Quando uma query é criada, informações de conexão são criadas nos bastidores, sendo que o papel da query é moldar os dados, enquanto as informações de conexão mantêm os dados da fonte e configuram a atualização conforme as configurações estabelecidas.

### 2.2 Estrutura Técnica dos Arquivos Excel
Arquivos Excel armazenam queries Power Query com informações de conexão que podem ser acessadas através de navegadores específicos. O painel "Queries & Connections" facilita a visualização e organização de todas as fontes de dados conectadas a uma pasta de trabalho.

## 3. Requisitos Funcionais

### 3.1 Extração de Dados (RF001)
**Descrição**: O sistema deve extrair informações completas sobre conexões Power Query de arquivos Excel.

**Critérios de Aceitação**:
- ✅ Detectar automaticamente a presença de queries Power Query
- ✅ Extrair código M de cada query identificada
- ✅ Capturar metadados de conexão (fonte de dados, última atualização, status)
- ✅ Identificar queries que são apenas conexões vs. queries carregadas em planilhas
- ✅ Suportar formatos .xlsx, .xlsm, .xlsb

**Entrada**: Arquivo(s) Excel
**Saída**: Estrutura de dados com todas as conexões identificadas

### 3.2 Organização Hierárquica (RF002)
**Descrição**: Organizar as queries identificando dependências e relacionamentos.

**Critérios de Aceitação**:
- ✅ Mapear dependências entre queries (queries que referenciam outras)
- ✅ Identificar queries de origem vs. queries derivadas
- ✅ Agrupar por fonte de dados quando possível
- ✅ Detectar queries que utilizam parâmetros

**Base Técnica**: Queries podem ser duplicadas, referenciadas, merged ou appended, criando uma hierarquia de dependências.

### 3.3 Listagem de Códigos M (RF003)
**Descrição**: Apresentar os códigos M de forma estruturada e compreensível.

**Critérios de Aceitação**:
- ✅ Exibir código M completo para cada query
- ✅ Identificar e destacar funções M utilizadas
- ✅ Extrair parâmetros de conexão (strings de conexão, caminhos de arquivo, etc.)
- ✅ Detectar queries que utilizam funções customizadas

**Base Técnica**: Queries M são compostas por variáveis, expressões e valores encapsulados por uma expressão let, onde cada passo é definido por um nome de variável.

### 3.4 Análise de Fontes de Dados (RF004)
**Descrição**: Categorizar e listar todas as fontes de dados identificadas.

**Critérios de Aceitação**:
- ✅ Identificar tipos de fonte (arquivo, banco de dados, web, etc.)
- ✅ Extrair strings de conexão quando aplicável
- ✅ Detectar credenciais embedadas (para alertas de segurança)
- ✅ Listar caminhos de arquivo e URLs utilizados

### 3.5 Relatório Consolidado (RF005)
**Descrição**: Gerar relatório detalhado das análises realizadas.

**Critérios de Aceitação**:
- ✅ Sumário executivo com estatísticas gerais
- ✅ Lista detalhada de todas as queries encontradas
- ✅ Mapeamento de dependências em formato visual ou tabular
- ✅ Códigos M organizados por query
- ✅ Alertas de segurança e governança
- ✅ Exportação em formatos múltiplos (JSON, Excel, HTML)

## 4. Requisitos Não-Funcionais

### 4.1 Performance (RNF001)
- **Tempo de processamento**: < 30 segundos para arquivos de até 50MB
- **Memória**: Utilização máxima de 2GB RAM durante processamento
- **Concorrência**: Suporte a processamento de até 5 arquivos simultaneamente

### 4.2 Compatibilidade (RNF002)
- **Formatos Excel**: .xlsx, .xlsm, .xlsb
- **Versões Excel**: 2016 ou superior (onde Power Query é nativo)
- **Sistemas Operacionais**: Windows 10+, macOS 10.15+, Linux (Ubuntu 20.04+)

### 4.3 Segurança (RNF003)
- **Processamento Local**: Arquivos não devem ser enviados para serviços externos
- **Logs de Auditoria**: Registrar todas as operações realizadas
- **Detecção de Credenciais**: Alertar sobre possíveis credenciais expostas

### 4.4 Usabilidade (RNF004)
- **Interface**: CLI e GUI disponíveis
- **Documentação**: Manual técnico e guia do usuário
- **Internacionalização**: Suporte inicial para PT-BR e EN-US

## 5. Arquitetura Técnica

### 5.1 Componentes Principais

#### 5.1.1 Extrator de Arquivos Excel
**Tecnologia Recomendada**: 
- Python com bibliotecas `openpyxl` ou `xlwings`
- Ou .NET com `Microsoft.Office.Interop.Excel`

**Responsabilidades**:
- Abertura e leitura de arquivos Excel
- Navegação pela estrutura interna do arquivo
- Extração de metadados de conexões

#### 5.1.2 Parser de Código M
**Base Técnica**: M é uma linguagem funcional case-sensitive com uma grande biblioteca de funções predefinidas.

**Responsabilidades**:
- Análise sintática do código M
- Identificação de funções utilizadas
- Extração de parâmetros e dependências

#### 5.1.3 Analisador de Dependências
**Responsabilidades**:
- Mapeamento de referências entre queries
- Construção de grafos de dependência
- Identificação de queries órfãs ou circulares

#### 5.1.4 Gerador de Relatórios
**Responsabilidades**:
- Consolidação de dados analisados
- Geração de relatórios em múltiplos formatos
- Criação de visualizações de dependências

### 5.2 Fluxo de Dados

```
Arquivo Excel → Extrator → Parser M → Analisador → Relatório
     ↓              ↓          ↓          ↓          ↓
  Validação    Metadados   Código M   Dependências  Output
```

## 6. Casos de Uso

### 6.1 Auditoria de Fontes de Dados
**Ator**: Auditor de TI
**Cenário**: Verificar todas as fontes de dados utilizadas em planilhas corporativas
**Fluxo**:
1. Selecionar pasta com arquivos Excel
2. Executar análise em lote
3. Revisar relatório consolidado
4. Identificar fontes não autorizadas ou inseguras

### 6.2 Migração de Ambiente
**Ator**: Desenvolvedor de BI
**Cenário**: Migrar planilhas de ambiente de desenvolvimento para produção
**Fluxo**:
1. Analisar planilhas do ambiente origem
2. Identificar dependências e caminhos hardcoded
3. Planejar mudanças necessárias nos códigos M
4. Validar integridade após migração

### 6.3 Otimização de Performance
**Ator**: Analista de Dados
**Cenário**: Identificar queries que podem estar causando lentidão
**Fluxo**:
1. Analisar arquivo Excel com problemas de performance
2. Revisar códigos M para identificar operações custosas
3. Mapear dependências para identificar gargalos
4. Propor otimizações baseadas na análise

## 7. Critérios de Sucesso

### 7.1 Métricas Quantitativas
- **Taxa de Detecção**: > 95% das queries Power Query presentes em arquivos
- **Precisão na Extração**: > 98% do código M extraído corretamente
- **Cobertura de Formatos**: 100% dos formatos Excel modernos (.xlsx, .xlsm, .xlsb)

### 7.2 Métricas Qualitativas
- **Satisfação do Usuário**: > 8/10 em pesquisas de satisfação
- **Redução de Tempo**: 80% menos tempo para documentar conexões manualmente
- **Detecção de Riscos**: Identificação proativa de problemas de segurança e governança

## 8. Roadmap de Desenvolvimento

### 8.1 Fase 1 - MVP (8 semanas)
- ✅ Extração básica de queries Power Query
- ✅ Parser simples de código M
- ✅ Relatório em formato JSON
- ✅ Interface CLI

### 8.2 Fase 2 - Aprimoramentos (6 semanas)
- ✅ Análise de dependências
- ✅ Interface gráfica básica
- ✅ Relatórios em Excel e HTML
- ✅ Detecção de credenciais expostas

### 8.3 Fase 3 - Recursos Avançados (8 semanas)
- ✅ Processamento em lote
- ✅ Visualização de dependências
- ✅ Otimizações de performance
- ✅ API REST para integração

### 8.4 Fase 4 - Enterprise (6 semanas)
- ✅ Integração com ferramentas de governança
- ✅ Dashboards executivos
- ✅ Alertas automáticos
- ✅ Deployment em containers

## 9. Riscos e Mitigações

### 9.1 Riscos Técnicos
| Risco | Probabilidade | Impacto | Mitigação |
|-------|---------------|---------|-----------|
| Mudanças no formato interno do Excel | Baixa | Alto | Manter biblioteca de compatibilidade e testes automatizados |
| Limitações da biblioteca de parsing | Média | Médio | Implementar parser customizado se necessário |
| Performance com arquivos grandes | Alta | Médio | Implementar processamento streaming e otimizações |

### 9.2 Riscos de Negócio
| Risco | Probabilidade | Impacto | Mitigação |
|-------|---------------|---------|-----------|
| Baixa adoção pelos usuários | Média | Alto | Foco em UX e demonstrações de valor |
| Competição com ferramentas existentes | Alta | Médio | Diferenciação através de recursos únicos |
| Mudanças regulatórias | Baixa | Alto | Monitoramento contínuo de compliance |

## 10. Conclusão

Este PRD estabelece as bases para desenvolvimento de uma ferramenta especializada na análise de conexões Power Query em arquivos Excel. Com o crescimento do uso de Power Query em ambientes corporativos e acadêmicos, a necessidade de ferramentas de governança e documentação tornou-se crítica.

A ferramenta proposta atenderá demandas reais de auditoria, migração e otimização, contribuindo para melhores práticas de gestão de dados em organizações que dependem intensivamente do Excel para análises.

### 10.1 Próximos Passos
1. **Aprovação do PRD**: Revisão e validação pelos stakeholders
2. **Definição da Equipe**: Alocação de recursos de desenvolvimento
3. **Prototipagem**: Desenvolvimento de proof of concept
4. **Validação com Usuários**: Testes com grupo piloto de usuários

---
**Documento**: PRD v1.0 - Analisador de Conexões Power Query Excel  
**Data**: Agosto 2025  
**Autor**: Equipe de Produto  
**Revisores**: Equipe Técnica, Stakeholders de Negócio  

---

### Referências Técnicas Utilizadas

As fontes consultadas incluem documentação oficial da Microsoft, pesquisas acadêmicas sobre Power Query, e recursos técnicos especializados que fundamentam as decisões arquiteturais e funcionais deste documento.
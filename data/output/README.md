# Dados de Saída

Este diretório contém os resultados gerados pela aplicação.

## Arquivos gerados:

### `dwell_events.csv`
Log de eventos de entrada/saída com as colunas:
- `master_id`: ID único da pessoa
- `zone_id`: ID da zona
- `event_type`: "entry" ou "exit"
- `timestamp`: Data/hora do evento

### Exemplo de conteúdo:
```csv
master_id,zone_id,event_type,timestamp
1,entrada,entry,2025-07-15T14:30:00Z
1,entrada,exit,2025-07-15T14:32:15Z
1,medicamentos,entry,2025-07-15T14:32:16Z
2,entrada,entry,2025-07-15T14:35:22Z
```

## Análise dos dados:
Use ferramentas como pandas, Excel ou Power BI para analisar os dados gerados.

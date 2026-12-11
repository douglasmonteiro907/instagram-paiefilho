# Como publicar o próximo Reel (pelo n8n)
1. `cd /home/user/instagram-paiefilho && git pull` (se não existir, clonar douglasmonteiro907/instagram-paiefilho).
2. `python3 via_n8n.py preparar` -> JSON {slug, params}. Se imprimir FILA VAZIA: não postar e avisar Douglas em uma linha.
3. Chamar mcp__n8n__execute_workflow (workflowId mrlWysGWYpzhBTrY, executionMode manual, triggerNodeName Entrada, inputs.webhookData.body = {method, path, params}) e ler a resposta com mcp__n8n__get_workflow_execution (includeData true, nodeNames ["Graph API"]):
   a) POST 17841467770801383/media com os params -> id do container
   b) GET <container> {fields: status_code} a cada ~30s até FINISHED (ERROR: parar e avisar)
   c) POST 17841467770801383/media_publish {creation_id: <container>} -> media id
   d) GET <media id> {fields: permalink}
4. `python3 via_n8n.py registrar <slug> <media id> <permalink>`; commit+push do publicados.log (pull --rebase se rejeitar).
5. Mandar o link ao Douglas em uma linha. Se der ERRO, avisar e não tentar outro jeito.
Na fila só entram Reels aprovados pelo Douglas. Publicar sem pedir ok.

# Integración Jira y GitHub Actions

Automatización de tickets Jira Cloud mediante Python y GitHub Actions. Cada push a una rama con una clave como `feature/TS-1-prueba` procesa el último commit: agrega un comentario con autor, rama, mensaje y enlace, cambia el estado a Code Review y asigna el campo Code Reviewer. Si no hay clave, termina sin consultar Jira.

## Configuración
Crear un proyecto Jira company-managed, un ticket, una transición hacia Code Review y un campo editable Code Reviewer de tipo User Picker (single user). Configurar los siguientes repository secrets en GitHub:

- `JIRA_BASE_URL`: URL del sitio Jira.
- `JIRA_EMAIL`: correo de la cuenta autorizada.
- `JIRA_API_TOKEN`: token API sin scopes para autenticación básica al sitio.
- `JIRA_REVIEWER_ACCOUNT_ID`: identificador Atlassian del revisor.

El script descubre el campo y la transición mediante REST API v3. No requiere dependencias externas. Nunca publicar valores de secrets.

## Pruebas
1. Push a `feature/TS-1-prueba` (usar la clave real): comprobar comentario, estado y revisor.
2. Push a `feature/sin-ticket`: comprobar ejecución exitosa y ausencia de cambios en Jira.

Documentación: https://developer.atlassian.com/cloud/jira/platform/rest/v3/ y https://docs.github.com/en/actions.

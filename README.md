# fsociety-Links-intercept-
FSOCIETY LINKS INTERCEPT

Descrição Técnica

O FSOCIETY LINKS INTERCEPT é uma aplicação desenvolvida em Python com interface gráfica baseada em PyQt5. Sua principal função é realizar varreduras em aplicações web para identificar páginas, diretórios e recursos potencialmente acessíveis publicamente.

Funcionamento

A ferramenta recebe uma URL como entrada e executa requisições HTTP para uma lista pré-definida de caminhos comuns encontrados em sistemas web, incluindo áreas administrativas, páginas de autenticação, APIs, arquivos de configuração, diretórios de backup, painéis de controle e outros recursos frequentemente utilizados em aplicações.

Durante a análise, o sistema registra os códigos de resposta retornados pelo servidor:

* 200 (OK): recurso acessível.
* 301/302/303/307/308: recurso redirecionado.
* 403 (Forbidden): acesso bloqueado.
* 404 (Not Found): recurso inexistente.
* Outros códigos: respostas específicas do servidor.

Recursos Principais

* Interface gráfica intuitiva desenvolvida com PyQt5.
* Configuração de timeout para requisições.
* Opção de validação de certificados SSL/TLS.
* Registro em tempo real dos resultados da varredura.
* Relatório resumido ao final da execução.
* Interrupção manual da análise pelo usuário.

Objetivo

A ferramenta pode ser utilizada em atividades de auditoria autorizada, inventário de aplicações web e avaliação de exposição de recursos públicos, auxiliando na identificação de páginas e diretórios acessíveis em servidores web.

Observação

O uso deve ocorrer apenas em sistemas próprios ou em ambientes onde exista autorização explícita para realização de testes. A execução contra sistemas de terceiros sem permissão pode violar políticas de uso, contratos ou legislações aplicáveis.

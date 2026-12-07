# EsToDoList

> Sistema web feito em Flask para organizar tarefas com categoria, prazo e prioridade, com login e banco de dados MySQL.

**Autor(a):** Lucas Gabriel Pereira Cavalcante da Silva
**Turma:** Técnico em Desenvolvimento de Sistemas, 2026/2
**Unidades curriculares:** Projetos de Software I - Programação Back-end - Banco de Dados
**Professores:** João Paulo Lepinsk de Macedo | Rafael Ribas de Lima
**Escola:** SENAI/SESI Itapeva

\---

## Sobre o projeto

O sistema EsToDoList resolve as dificuldade que os estudantes têm de lembrar das lições de casa e das provas.
Ele é usado por professores e alunos: o professor cadastra, edita e exclui as tarefas e provas na agenda, dizendo a matéria, a página ou o assunto que vai cair.
O aluno vê tudo organizado por dia, recebe um aviso quando uma tarefa muda e marca o que já fez, que fica com um certo do lado.
Também dá para pesquisar por matéria e navegar pelo calendário mês a mês.

## Funcionalidades

* \[x] Entrar no sistema com login e sair (logout)
* \[x] Proteger as páginas: sem login, o sistema manda para a tela de entrada
* \[x] Cadastrar tarefa, com nome, descrição, categoria, prazo e prioridade
* \[x] Listar as tarefas, com a prioridade e o status de cada uma
* \[x] Validar o formulário (campos obrigatórios e prazo válido)
* \[x] Concluir tarefa
* \[x] Editar tarefa
* \[x] Excluir tarefa, com tela de confirmação
* \[x] Reabrir tarefa concluída (desafio da Aula 19)
* \[ ] Publicar o sistema na internet (deploy), previsto para a próxima aula

## Telas
![alt text](docs/prints/image.png)
![alt text](<docs/prints/imagem 01.png>)
![alt text](<docs/prints/imagem 03.png>)
![alt text](docs/prints/04.png)
![alt text](docs/prints/05.png)
![alt text](docs/prints/06.png)
![alt text](docs/prints/07.png)
![alt text](docs/prints/08.png)
## Tecnologias usadas

|Parte|Tecnologia|
|-|-|
|Linguagem|Python 3|
|Framework web|Flask|
|Páginas (templates)|HTML com Jinja|
|Estilo|Tailwind CSS (pela CDN) e um `style.css`|
|Banco de dados|MySQL|
|Conexão com o banco|mysql-connector-python|
|Controle de versão|Git e GitHub|

## Como rodar no seu computador

### O que você precisa ter instalado

* Python 3 (confira com `python --version`)
* MySQL Server e MySQL Workbench
* Git

### Passo a passo

**1. Baixe o projeto**

```
git clone https://github.com/lucasgpdev/estodolistweb.git
cd estodolistweb
```

**2. Instale as bibliotecas**

```
pip install flask mysql-connector-python
```

**3. Crie o banco de dados**

Abra o arquivo `scriptdb.sql` no MySQL Workbench e clique no raio para executar.

> \*\*Atenção:\*\* esse script apaga o banco `estodolist` e todas as tarefas cadastradas toda vez que é executado.

**4. Confira a conexão com o banco**

No arquivo `database.py`, na função `conectar`, confira se `host`, `user`, `password` e `database` são os do **seu** MySQL.

**5. Ligue o sistema**

```
python app.py
```

**6. Abra no navegador**

Acesse `http://localhost:5000`. O login de teste está definido no início do `app.py` (`ADMIN\_EMAIL` e `ADMIN\_SENHA`).

## Estrutura do projeto

```
estodolistweb/
├── app.py                 # Rotas do site (o "cérebro")
├── database.py            # Funções que conversam com o banco (SQL)
├── scriptdb.sql           # Cria o banco e a tabela
├── tarefas.sql            # Tarefas de exemplo para testar
├── teste_banco.py         # Testa a conexão com o banco
├── docs/
│   └── prints/            # Prints das telas usados neste README
├── static/
│   ├── style.css          # Estilos próprios
│   └── img/
│       └── erro404.webp   # Imagem da página de erro
├── templates/
│   ├── base.html          # Molde de todas as páginas
│   ├── \_mensagens.html    # Mensagens (flash) de aviso
│   ├── index.html         # Lista de tarefas
│   ├── formulario.html    # Cadastrar e editar tarefa
│   ├── confirmar\_exclusao.html
│   ├── erro404.html       # Página de "não encontrado"
│   └── login.html
└── README.md
```

## Rotas do sistema

|Rota|Método|O que faz|
|-|-|-|
|`/`|GET|Mostra a lista de tarefas|
|`/login`|GET e POST|Mostra o formulário e confere e-mail e senha|
|`/logout`|GET|Encerra o acesso e volta para o login|
|`/adicionar`|GET e POST|Mostra o formulário e cadastra a tarefa|
|`/editar/<id>`|GET e POST|Mostra o formulário preenchido e salva a alteração|
|`/concluir/<id>`|POST|Muda o status da tarefa para Concluída|
|`/reabrir/<id>`|POST|Volta a tarefa concluída para Pendente|
|`/excluir/<id>`|GET e POST|Pede a confirmação e apaga a tarefa|

## Banco de dados

Tabela `tarefa`:

|Coluna|Tipo|Observação|
|-|-|-|
|`idTarefa`|INT|Chave primária, numerada sozinha pelo MySQL|
|`nomeTarefa`|VARCHAR(30)|Obrigatório|
|`descricao`|VARCHAR(100)|Opcional|
|`categoria`|VARCHAR(30)|Obrigatório|
|`dataPrazo`|DATE|Obrigatório|
|`prioridade`|ENUM|`ALTA`, `MEDIA` ou `BAIXA`|
|`status`|ENUM|`Pendente`, `Concluída` ou `Não realizada` (padrão: Pendente)|

## Desafio da Aula 19: reabrir tarefa

**O problema:** Antes, quando uma tarefa era marcada como concluída, não tinha como voltar atrás. Se a pessoa clicasse em Concluir sem querer, ou percebesse que ainda faltava alguma coisa, a tarefa ficava concluída para sempre. O botão Reabrir resolve isso.

**Como resolvi:**

* Em `database.py`: a função `reabrir_tarefa` recebe o id da tarefa e usa o comando `UPDATE tarefa SET status = 'Pendente' WHERE idTarefa = %s` para voltar o status para Pendente. Ela faz o `commit` para salvar e, se der erro, faz o `rollback` e retorna False.
* Em `app.py`: a rota `/reabrir/<id>` primeiro busca a tarefa e confere se ela existe e se está mesmo Concluída. Se não estiver, mostra um aviso e não muda nada. Ela aceita só POST porque muda dados no banco, e assim a tarefa não é reaberta só por alguém abrir o link no navegador.
* Em `index.html`: usei um `{% if tarefa.status != "Concluída" %}`. Se a tarefa não está concluída, aparece o botão Concluir; no `{% else %}`, que é quando ela está concluída, aparece o botão Reabrir no lugar.

**O que aprendi / maior dificuldade:** Aprendi que dá para reaproveitar a mesma ideia da rota de concluir, só trocando o status e a condição. A maior dificuldade foi fazer o botão certo aparecer em cada tarefa usando o `if` e o `else` do Jinja.

## Limitações conhecidas

* A chave secreta da sessão, a senha do MySQL e o login de teste ainda estão escritos **dentro do código**. Isso é aceitável só no seu computador. Antes de publicar o sistema na internet, esses segredos vão para variáveis de ambiente (assunto da próxima aula).
* Existe um único usuário de teste; não há cadastro de usuários.
* Ainda não dá para filtrar, buscar ou ordenar as tarefas; todas aparecem juntas na mesma lista.

## Próximos passos

* \[ ] Publicar o sistema na internet (deploy)
* \[ ] Mover os segredos do código para variáveis de ambiente
* \[ ] Filtrar as tarefas por categoria e ordenar por prazo

## Autor(a)

**Lucas Gabriel Pereira Cavalcante da Silva**

* GitHub: [https://github.com/lucasgpdev](https://github.com/lucasgpdev)
* E-mail: \[seu-email@exemplo.com]


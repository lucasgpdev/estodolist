# ---------------- Importações ----------------
from datetime import date  # Para validar a data de prazo
from flask import Flask, render_template, request, session, redirect, flash
from database import (consultar_tarefas, inserir_tarefa, buscar_tarefas, concluir_tarefa, apagar_tarefa)

# ---------------- Configuração do Flask ----------------
app = Flask(__name__)
app.secret_key = "dssenai"  # Chave secreta usada para proteger a sessão e o flash


# ---------------- Constantes ----------------
# Dados de acesso do ADMIN
ADMIN_EMAIL = "lucas@gmail.com"
ADMIN_SENHA = "12345678"

# Opções válidas que aparecem no formulário
CATEGORIAS = ["Escola", "Trabalho", "Projetos", "Pessoal", "Saúde", "Outros"]
PRIORIDADES = ("ALTA", "MEDIA", "BAIXA")


# ============================================================
#  Funções auxiliares
# ============================================================

def validar_tarefa(nome, descricao, categoria, prazo, prioridade):
    """Confere os campos do formulário.
    Retorna uma LISTA de mensagens de erro (lista vazia = tudo certo)."""
    erros = []

    # Nome: entre 5 e 30 caracteres e não pode ser só número
    if len(nome) < 5 or len(nome) > 30 or nome.isdigit():
        erros.append("Nome: de 5 a 30 caracteres, não só números.")

    # Descrição: opcional, mas com no máximo 100 caracteres
    if len(descricao) > 100:
        erros.append("Descrição: no máximo 100 caracteres.")

    # Categoria: precisa ser uma das opções da lista CATEGORIAS
    if categoria not in CATEGORIAS:
        erros.append("Categoria inválida.")

    # Prazo: precisa ser uma data válida e não pode estar no passado
    try:
        data = date.fromisoformat(prazo)  # O input type="date" envia no formato AAAA-MM-DD
        if data < date.today():
            erros.append("Prazo: a data não pode estar no passado.")
    except ValueError:  # Campo vazio ou data em formato errado
        erros.append("Prazo: informe uma data válida.")

    # Prioridade: precisa ser ALTA, MEDIA ou BAIXA
    if prioridade not in PRIORIDADES:
        erros.append("Prioridade inválida.")

    return erros


# ============================================================
#  Rotas de acesso (login / logout)
# ============================================================

@app.route("/login", methods=["GET", "POST"])
def login():
    # Se já está logado, não precisa ver o login de novo
    if "login" in session:
        return redirect("/")

    # GET: só mostra a página de login
    if request.method == "GET":
        return render_template("login.html")

    # POST: pega os dados do formulário (pelo atributo name dos inputs)
    email = request.form.get("email")
    senha = request.form.get("senha")

    # Confere se os dados batem com os do ADMIN
    if email == ADMIN_EMAIL and senha == ADMIN_SENHA:
        session["login"] = True  # Cria a sessão "login"
        return redirect("/")     # Manda para a página inicial

    # Dados errados: volta para o login com mensagem de erro
    return render_template("login.html", msgerro="E-mail ou senha incorretos.")


@app.route("/logout")
def logout():
    session.clear()  # Apaga todos os dados da sessão (desloga)
    return redirect("/login")


# ============================================================
#  Rotas de tarefas
# ============================================================

@app.route("/")  # Página inicial - lista de tarefas
def index():
    # Só entra quem está logado
    if "login" not in session:
        return redirect("/login")

    tarefas = consultar_tarefas()  # Busca todas as tarefas no banco
    return render_template("index.html", tarefas=tarefas)


@app.route("/adicionar", methods=["GET", "POST"])  # Formulário de nova tarefa
def adicionar():
    # Só entra quem está logado
    if "login" not in session:
        return redirect("/login")

    # GET: mostra o formulário vazio
    if request.method == "GET":
        return render_template("formulario.html", categorias=CATEGORIAS, dados={}, erros=[])

    # POST: lê os campos enviados (.strip() tira espaços do começo e do fim)
    nome_tarefa = request.form.get("nome_tarefa", "").strip()
    descricao = request.form.get("descricao", "").strip()
    categoria = request.form.get("categoria", "").strip()
    data_prazo = request.form.get("data_prazo", "")
    prioridade = request.form.get("prioridade", "")

    # Valida os campos
    erros = validar_tarefa(nome_tarefa, descricao, categoria, data_prazo, prioridade)

    # Se tiver erro, volta para o formulário mantendo o que o usuário digitou
    if erros:
        return render_template("formulario.html", categorias=CATEGORIAS,
                               dados=request.form, erros=erros)

    # Tudo certo: grava no banco e avisa o resultado com flash
    if inserir_tarefa(nome_tarefa, descricao, categoria, data_prazo, prioridade):
        flash("Tarefa adicionada com sucesso!")
    else:
        flash("Não foi possível salvar. Confira a conexão com o banco.")

    return redirect("/")


@app.route("/concluir/<int:idtarefa>", methods=["POST"])  # Marca uma tarefa como concluída
def concluir(idtarefa):
    # <int:idtarefa> pega o número que vem na URL (ex.: /concluir/4 -> idtarefa = 4)
    # Só aceita POST: o botão "Concluir" fica dentro de um <form method="post">

    # Busca a tarefa no banco pelo id
    tarefa = buscar_tarefas(idtarefa)

    # Se a tarefa não existe ou já foi concluída, não há o que fazer
    if tarefa is None or tarefa["status"] == "concluida":
        flash("Não há o que concluir nessa tarefa.")
    # Tenta concluir no banco (a função retorna True se deu certo)
    elif concluir_tarefa(idtarefa):
        flash("Tarefa concluída. Bom trabalho!")
    # Deu erro no banco
    else:
        flash("Não foi possível concluir a tarefa.")

    # Em todos os casos, volta para a lista de tarefas
    return redirect("/")


@app.route("/excluir/<int:idtarefa>", methods=["GET", "POST"])  # Exclui uma tarefa (com confirmação)
def excluir(idtarefa):
    # <int:idtarefa> pega o número que vem na URL (ex.: /excluir/4 -> idtarefa = 4)

    # Busca a tarefa no banco pelo id
    tarefa = buscar_tarefas(idtarefa)

    # Se a tarefa não existe, avisa e volta para a lista
    if tarefa is None:
        flash("Tarefa não encontrada.")
        return redirect("/")

    # GET: só mostra a tela "Excluir esta tarefa?" com o nome dela
    if request.method == "GET":
        return render_template("confirmar_exclusao.html", tarefa=tarefa)

    # POST: o usuário clicou em "Sim, excluir" -> apaga do banco
    apagar_tarefa(idtarefa)
    flash("Tarefa excluída.")
    return redirect("/")  # Volta para a lista de tarefas


# ============================================================
#  Tratamento de erros
# ============================================================

@app.errorhandler(404)  # Página não encontrada
def not_found(erro):
    return render_template("erro404.html"), 404  # 404 = código HTTP correto


# ============================================================
#  Inicia o servidor
# ============================================================
# Fica sempre no FINAL do arquivo: o app.run() "trava" aqui enquanto o
# servidor roda, então o que vier depois dele não é carregado.
if __name__ == "__main__":
    app.run(debug=True, port=5000)
    # Para acessar de outro computador da rede: app.run(host="0.0.0.0", debug=True, port=5000)
    
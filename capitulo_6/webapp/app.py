# importa o objeto Flask do module flask
# quando um obj eh importado de um module usando "from" da instrucao "import", nao ha necessidade de qualificar
# totalmente o nome importado no codigo
# session, suporte da sessao, tecnologia baseada em coockies no navegador
# o render_template do jinja2 procura por arquivos no diretorio templates por padrao
# request eh o objeto que conseguimos recuperar os dados do request
from flask import Flask, session, render_template, request

import swimclub, logging

# configura o logging
logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )
logger = logging.getLogger(__name__)


# cria um novo obj "Flask" chamado "app"
# o "dunder name" associa o webapp no namespace atual do codigo (exigencia do Flask)
app = Flask(__name__)

# para ativar a session precisa importar session do Flask e atribuir um valor para secret_key
app.secret_key = " You will never guess..."


# o simbolo '@' eh um decorador do Python.
# esse decorador associa uma requisicao http get para a url "/"
# e a definicao da funcao na proxima linha
@app.get("/")
def index():
    # retorna quando a func index eh chamada
    return render_template(
        "index.html",
        title="Welcome to the Swimclub system",
    )

# popula o session com os dados dos swimmers
def populate_data():
    # carrega os dados somente uma vez na session
    if "swimmers" not in session:
        logger.info("Populating data from swimmers")
        session["swimmers"] = {}
        swimmers = swimclub.list_names_from_files_path(swimclub.FOLDER)
        for swimmer_name, files in swimmers.items():
            session["swimmers"][swimmer_name] = files

# recupera os nomes de todos os swimmers
@app.get("/swimmers")
def display_swimmers():
    populate_data()
    return render_template(
        "select.html",
        title="Select a swimmer",
        url="/showfiles",
        select_id="swimmer",
        data=sorted(session["swimmers"]),
    )


@app.get("/files/<swimmer_name>")
def get_swimmers_files(swimmer_name):
    populate_data()
    if swimmer_name not in session["swimmers"]:
        return str([])
    return str(session["swimmers"][swimmer_name])

@app.post("/showfiles")
def display_swimmer_files():
    populate_data()
    name = request.form["swimmer"]
    if name not in session["swimmers"]:
        return render_template(
            "select.html",
            title="No event has founded",
            url="/swimmers",
            data=[]
        )
    return render_template(
        "select.html",
        title="Select an event",
        url="/showbarchart",
        select_id="file",
        data=sorted(session["swimmers"][name])
    )

@app.post("/showbarchart")
def show_bar_chart():
    file_id = request.form["file"]
    location = swimclub.produce_bar_chart(file_id, "templates/")
    # index -1 -> primeiro da direita para esquerda, ou seja, ultimo elemento de uma lista
    return render_template(location.split("/"[-1]))

# famosa expressao "dunder name = dunder main".
if __name__ == "__main__":
    # executa o servidor web do Flask e fornece o codigo webapp
    app.run(debug=True)
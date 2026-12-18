import statistics as st
import os
import hfpy_utils
import json

# diretorio base onde este modulo esta localizado
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# constante do diretorio com os arquivos para processar
# esse e o workaround do BASE_DIR e para forcar o interpretador do Python a
# ler os diretorios deste capitulo_6/webapp por conta da config do settings do launch.json do vscode que nao define
# cmd, entao o Flask inicia na raiz do projeto 
# Por que o swimdata/ tinha dado problema:
# Porque o Flask adiciona a pasta no sys.path, mas não altera o cwd (diretório atual do processo), que continuou sendo a raiz do workspace.
# Resumindo a regra de ouro do Python:
# • import ... → usa sys.path (que apontava para capitulo_6/webapp). (config no .vscode/launch.json - FLASK_APP)
# • open("swimdata/...") / os.listdir("swimdata/") → usa cwd (que apontava para a raiz do projeto).
FOLDER = os.path.join(BASE_DIR, "swimdata") + os.sep

# constante do diretorio onde serao salvos os arquivo bar charts html
CHARTS = "charts/"

# constante do nome do arquivo onde reside os dados records a serem adicionados ao grafico
JSONDATA = os.path.join(BASE_DIR, "records.json")

# 1 _ na frente do nome da func significa que eh de uso interno.
# 2 __ na frente do nome da func significa que n deve ser usado de maneira nenhuma
# no py n existe palavras chaves igual no java, como: private ou public.
# e nem public e private no Go (maiusculo, minusculo)
# eh apenas uma convensao, o que significa que ainda pode ser invocado por fora, tanto _ ou __
def _convert_filename_to_data(fn: str) -> list[str]:
    if fn != None and len(fn) > 0:
        return fn.removesuffix(".txt").split("-")
    else:
        return ""

    
def _read_all_lines_from_file(fn: str) -> list[str]:
    lines = []
    with open(fn) as file:
        lns = file.readlines()
        for line in lns:
            if len(line) > 0:
                lines.append(line.strip())
    return lines


def _convert_lines_to_time_str(lines: list[str]) -> list[str]:
    times = []
    if len(lines) > 0:
        for l in lines:
            times.extend(l.split(","))

    return times


def _convert_times_str_to_hundreadths(tstr: list[str]) -> list[int]:
    hundreadths = []
    if len(tstr) > 0:
        for t in tstr:
            # if str.find(t, ":") > 0: versao 1
            # versao 2
            if ":" in t:
                minutes, rest = t.split(":")
                seconds_str, hundreadths_str = rest.split(".")
            else:
                minutes = 0
                seconds_str, hundreadths_str = t.split(".")
            converts = (int(minutes) * 60 * 100) + (int(seconds_str) * 100) + int(hundreadths_str)
            hundreadths.append(converts)

    return hundreadths
    
    
def _average_from_hundreadths(nums: list[int]) -> float:
    return st.mean(nums)

    
def _converts_average_to_times_str(num: float) -> str:
    time_str = ""
    if num > 0:
        # utilizando especificadores de formato de string com 2 casas decimais (:.2f) com f-strings
        # voltado a formatcao do dado
        seconds_str, hundreadths_str = f"{(num / 100):.2f}".split(".")
        # print(seconds_str, hundreadths_str)
        minutes = int(seconds_str) // 60
        seconds = int(seconds_str) - minutes * 60
        # especificador de formato "0>2" instrui a f-string para preencher a esquerda o valor "seconds" com zero se necessario
        time_str = f"{minutes:0>2}:{seconds:0>2}.{hundreadths_str}"

    return time_str


def produce_bar_chart(fn, location=CHARTS):
    """Given the name of a swimmer's file, produce a HTML/SVG-based bar charts.

    Save the chart to the CHARTS folder (default location if not given). Return the path to the bar chart file.
    """
    swimmer, age, distance, stroke, times, average, converts = read_swim_data((fn))
    from_max = max(converts)

    # html title
    title = f"{swimmer} (Under {age}) {distance} {stroke}"
    
    header = f"""<!DOCTYPE html>
<html>
    <head>
        <title>{title}</title>
        <link rel="stylesheet" href="/static/webapp.css"/>
    </head>
    <body>
        <h2>{title}</h2>"""
    
    # html body
    body = ""
    for n, t in enumerate(times):
        bar_width = hfpy_utils.convert2range(converts[n], 0, from_max, 0, 350)
        body += f"""
        <svg height="30" width="400">
            <rect height="30" width="{bar_width}" style="fill:rgb(0,0,255);" />
        </svg>{t}<br />"""

    # html footer
    with open(JSONDATA) as jf:
        records = json.load(jf)
    COURSES = ("LC Men", "LC Women", "SC Men", "SC Women")
    times_records = []
    for course in COURSES:
        times_records.append(records[course][event_lookup(fn)])

    footer = f"""
        <p>Average time: {average}</p>
        <p>M: {times_records[0]} ({times_records[2]})<br />W: {times_records[1]} ({times_records[3]})</p>
    </body>
</html>"""

    # page html
    page = f"{header}{body}{footer}"
    # os.path.join... correcao necessaria por conta de estar registrado no settings da IDE
    # que o .venv do py interprete todo o projeto a partir da raiz do projeto
    location = os.path.join(BASE_DIR, location.removesuffix("/")) + os.sep
    save_to = f"{location}{fn.replace(".txt", ".html")}"

    # grava os dados no arquivo
    with open(save_to, "w") as sf:
        print(page, file=sf)

    # retorna o local do arquivo gerado
    return save_to

def read_swim_data(filename):
    # """ esse tipo de comentario eh conhecido como docstring no py
    """Return swim data from a file.

    Given the name of a swimmer's file (in filename), extract all the required
    data, then return it to the caller as a tuple.
    """

    # extrai os dados do nome do arquivo\n",
    swimmer, age, distance, stroke = _convert_filename_to_data(filename)

    # extrai os dados do arquivo\n",
    lines = _read_all_lines_from_file(FOLDER + filename)
    times_str = _convert_lines_to_time_str(lines)
    converts = _convert_times_str_to_hundreadths(times_str)
    average = _average_from_hundreadths(converts)
    average_str = _converts_average_to_times_str(average)

    # reverter as listas para ficar na ordem que o cliente quer
    times_str.reverse()
    converts.reverse()

    return swimmer, age, distance, stroke, times_str, average_str, converts # Returned as a tuple.

def list_file_names_from_path(path):
    """Return file names from a given path.

    List all files from a given path.
    Will be ignored file like '.DS_Store'.
    """
    swim_files = os.listdir(path)
    swim_files.remove(".DS_Store")
    return swim_files # Returned the list of file's name from given path.

def list_names_from_files_path(path):
    """Return swimmer names from a files from a given path without duplicate it.
    
    List all swimmer names from a files from a given path.
    """
    swimmers = {}
    swim_files = list_file_names_from_path(path)
    for sf in swim_files:
        name, *_ = read_swim_data(sf)
        if name not in swimmers:
            swimmers[name] = []
        swimmers[name].append(sf)

    return swimmers


def list_files_from_swimmer(swimmer_name):
    """Return the swimmer files from a specific swimmer name"""
    
    swimmers = list_names_from_files_path(FOLDER)
    if swimmer_name not in swimmers:
        return []
    return swimmers[swimmer_name]

def event_lookup(event):
    """Convert from filenames to dictionary keys.
    
    Given an event descriptor (the name of a swimmer's file), convert
    the descriptor into lookup key which can be used with the "records"
    dictionary.
    """
    conversions = {
        "Free": "freestyle",
        "Back": "backstroke",
        "Breast": "breaststroke",
        "Fly": "butterfly",
        "IM": "individual medley",
    }
    *_, distance, stroke = event.removesuffix(".txt").split("-")
    return f"{distance.replace("m", " m")} {conversions[stroke]}"
import statistics as st

# constante do diretorio com os arquivos para processar
FOLDER = "swimdata/"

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
        seconds_str, hundreadths_str = str(round(num / 100, 2)).split(".")
        minutes = int(seconds_str) // 60
        seconds = int(seconds_str) - minutes * 60
        return str(minutes) + ":" + str(seconds) + "." + hundreadths_str

    return time_str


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

    return swimmer, age, distance, stroke, times_str, average_str # Returned as a tuple.
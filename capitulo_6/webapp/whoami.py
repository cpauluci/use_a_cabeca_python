# quando esse codigo eh executado diretamente pelo interpretador Python
# o valor do dunder __name__ sera '__main__' por padrao.
#
# quando esse module whoami for importado por outro arquivo e for executado indiretamente pelo interpretador Python
# o valor do dunder __name__ sera o nome do module 'whoami'.
# isso permite controlar o comportamento para imports e execucao direta
print(f"Hello, I'm {__name__}.")
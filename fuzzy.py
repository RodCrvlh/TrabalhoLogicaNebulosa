import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl 
import matplotlib.pyplot as plt
from sqlInjections import SQLINJECTION
from htmlInjections import HTMLINJECTION
from linuxCommands import LINUXCOMMANDS

class Fuzzy:

    def __init__(self):
        
        n_suspeita = np.arange(0, 21, 1)
    
        self.antecedentes = {
            'sql_email': ctrl.Antecedent(n_suspeita, 'sql_email'),
            'html_email': ctrl.Antecedent(n_suspeita, 'html_email'),
            'linux_email': ctrl.Antecedent(n_suspeita, 'linux_email'),
            'especial_email': ctrl.Antecedent(n_suspeita, 'especial_email'),
            'sql_senha': ctrl.Antecedent(n_suspeita, 'sql_senha'),
            'html_senha': ctrl.Antecedent(n_suspeita, 'html_senha'),
            'linux_senha': ctrl.Antecedent(n_suspeita, 'linux_senha'),
            'especial_senha':  ctrl.Antecedent(n_suspeita, 'especial_senha')
        }

        self.acao = ctrl.Consequent(np.arange(0, 21, 1), 'Nivel de Suspeita')

        self.definindoFuncaoDePertencimento()
        self.inferencia() 

    
    def definindoFuncaoDePertencimento(self):
        # Acessamos cada objeto Antecedent que criamos no dicionário self.antecedentes
        for nome, ant in self.antecedentes.items():
            # Definimos as funções de pertinência trimf (triangular)
            # Baixa: 0 a 5, Média: 5 a 10, Alta: 10 a 20
            ant['baixa'] = fuzz.trimf(ant.universe, [0, 0, 10])
            ant['media'] = fuzz.trimf(ant.universe, [0, 10, 20])
            ant['alta']  = fuzz.trimf(ant.universe, [10, 20, 20])

    def inferencia(self):

        self.acao['permitir'] = fuzz.trimf(self.acao.universe,  [0, 0, 10])
        self.acao['alertar'] = fuzz.trimf(self.acao.universe, [5, 10, 20])
        self.acao['bloquear'] = fuzz.trimf(self.acao.universe, [10, 20, 20])  

         # Regras de Bloqueio (Se qualquer campo estiver 'alta' em algo grave, bloqueia)
        regra_sql   = ctrl.Rule(self.antecedentes['sql_email']['alta'] | self.antecedentes['sql_senha']['alta'], self.acao['bloquear'])
        regra_html = ctrl.Rule(self.antecedentes['html_email']['alta'] | self.antecedentes['html_senha']['alta'], self.acao['bloquear'])
        regra_linux_alta = ctrl.Rule(self.antecedentes['linux_email']['media'] & self.antecedentes['linux_senha']['media'], self.acao['bloquear'])

        
        # Regras de Alerta (Se comandos linux ou especiais estiverem 'media', alerta)
        regra_linux_media = ctrl.Rule(self.antecedentes['linux_email']['media'] | self.antecedentes['linux_senha']['media'], self.acao['alertar'])
        regra_especial = ctrl.Rule(self.antecedentes['especial_email']['media'] | self.antecedentes['especial_senha']['media'], self.acao['alertar'])
        
        # Regra de Permissão (Só permite se TUDO estiver 'baixa')
        # Usamos o operador & (E) para exigir que todos os campos sejam seguros
        regra_seguro = ctrl.Rule(
            self.antecedentes['sql_email']['baixa'] & self.antecedentes['sql_senha']['baixa'] &
            self.antecedentes['html_email']['baixa'] & self.antecedentes['html_senha']['baixa'] &
            self.antecedentes['linux_email']['baixa'] & self.antecedentes['linux_senha']['baixa'], 
            self.acao['permitir']
        )

        self.sistema = ctrl.ControlSystem([regra_sql, regra_html, regra_linux_media,regra_linux_alta, regra_especial, regra_seguro])
        self.simulacao = ctrl.ControlSystemSimulation(self.sistema)

    
    def get_pontuacao(self, entrada, categoria):
        
        pontuacao = 0
        peso = 20

        if categoria == LINUXCOMMANDS:
            peso = 10

        for pattern in categoria:
            if pattern.value in entrada:
                pontuacao += peso
        
        return min(pontuacao, 20)
    
    def contar_especiais(self, entrada):
        
        pontuacao = 0

        caracteresEspeciais = "/--<>={'}[](;)"

        for char in caracteresEspeciais:
            pontuacao += entrada.count(char)    

        
        return min(pontuacao, 20)

    
    def calcularPontuacao(self, email, senha):
        
        pontuacao = 0
        email = email.lower()
        senha = senha.lower()


        if pontuacao > 20:
            pontuacao = 20
            
        return {
        'sql_email':    self.get_pontuacao(email, SQLINJECTION),
        'html_email':   self.get_pontuacao(email, HTMLINJECTION),
        'linux_email':  self.get_pontuacao(email, LINUXCOMMANDS),
        'especial_email': self.contar_especiais(email),
        'sql_senha':    self.get_pontuacao(senha, SQLINJECTION),
        'html_senha':   self.get_pontuacao(senha, HTMLINJECTION),
        'linux_senha':  self.get_pontuacao(senha, LINUXCOMMANDS),
        'especial_senha': self.contar_especiais(senha)
    }

    def defuzzificacao(self, entrada1, entrada2):

        pontuacoes = self.calcularPontuacao(entrada1, entrada2)

        print("Pontuações recebidas:", pontuacoes)

        self.simulacao.input['sql_email'] = pontuacoes['sql_email']
        self.simulacao.input['html_email'] = pontuacoes['html_email']
        self.simulacao.input['linux_email'] = pontuacoes['linux_email']
        self.simulacao.input['especial_email'] = pontuacoes['especial_email']
        
        

        self.simulacao.input['sql_senha'] = pontuacoes['sql_senha']
        self.simulacao.input['html_senha'] = pontuacoes['html_senha']
        self.simulacao.input['linux_senha'] = pontuacoes['linux_senha']
        self.simulacao.input['especial_senha'] = pontuacoes['especial_senha']


        self.simulacao.compute()

        resultado = self.simulacao.output['Nivel de Suspeita']
       
        return resultado
    
    def mostrar_grafico(self):
        
        self.acao.view(sim=self.simulacao)
        plt.show()
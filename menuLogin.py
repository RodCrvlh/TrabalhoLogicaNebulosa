from tkinter import *
from tkinter import ttk, messagebox

class MenuLogin:
    def __init__(self, motor_fuzzy):
        self.motor_fuzzy = motor_fuzzy 
        self.root = Tk()
        self.inicializar()

    def inicializar(self):
        frm = ttk.Frame(self.root, padding=20)
        frm.grid()

        self.avisoLabel = ttk.Label(frm, text="")
        self.avisoLabel.grid(column=0, row=0)


        ttk.Label(frm, text="Email:").grid(column=0, row=1)
        self.entryEmail = Entry(frm)
        self.entryEmail.grid(column=0, row=2)

        ttk.Label(frm, text="Senha:").grid(column=0, row=3)
        self.entrySenha = Entry(frm, show="*") # show="*" esconde a senha
        self.entrySenha.grid(column=0, row=4)

        # O botão agora chama o método interno de validação
        buttonLogar = ttk.Button(frm, text="Logar", command=self.validar_e_logar)
        buttonLogar.grid(column=0, row=5, pady=10)

        buttonGrafico = ttk.Button(frm, text="Gráfico", command=self.grafico)
        buttonGrafico.grid(column=0, row=6, pady=10)

        self.root.mainloop()

    def validar_e_logar(self):
        
        email = self.entryEmail.get()
        senha = self.entrySenha.get()

        risco = self.motor_fuzzy.defuzzificacao(email, senha)

        self.avisoLabel

        if risco >= 15:
            self.avisoLabel.config(text ="Acesso Bloqueado!")
        elif risco >=10:
            self.avisoLabel.config(text="Alerta! Possível Invasor!")
        else:
            self.avisoLabel.config(text="Login permitido")

    def grafico(self):
        self.motor_fuzzy.mostrar_grafico()
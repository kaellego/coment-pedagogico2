import random

class GeradorManual:
    def __init__(self):
        self.banco_de_dados = {
            "GERAL": [
                "Excelente palestra! Conteúdo muito relevante para 2026. 👏",
                "Incrível a forma como a TRI e TCT foram abordadas. 📚",
                "Aprendendo muito com essas reflexões sobre avaliação! ✨",
                "Parabéns ao palestrante Dalton pelo domínio do assunto. 🎓",
                "Dicas valiosas sobre traços latentes para aplicar no ensino! 🚀",
                "Sensacional essa abordagem pedagógica moderna.",
                "Muito bom acompanhar essas inovações na AnySolutions.ai.",
                "Reflexão necessária sobre a consistência na educação."
            ]
        }
        self.historico = []

    def obter_comentario(self, tema="GERAL"):
        tema_limpo = str(tema).upper().strip()
        opcoes = self.banco_de_dados.get(tema_limpo, self.banco_de_dados["GERAL"])
        escolha = random.choice(opcoes)
        self.historico.append(escolha)
        return escolha
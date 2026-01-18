import time
import random
import os
import threading
from playwright.sync_api import sync_playwright
from ai_engine import GeradorManual

class CanalPontuacaoBot:
    def __init__(self, usuario, senha, navegador_tipo):
        self.gerador = GeradorManual()
        self.usuario = usuario
        self.senha = senha
        self.navegador_tipo = navegador_tipo # 'chromium' ou 'firefox'
        self.nome_usuario = "WELLINGTON SOARES DE MORAES" 
        self.session_file = f"sessao_{navegador_tipo}.json"
        self.url_canal = "https://semanapedagogica.cadernovirtual.com.br/aluno/canais/11/83"

    def apagar_meu_comentario(self, page):
        try:
            time.sleep(4) 
            # Busca o container do SEU comentário e localiza a lixeira dentro dele
            meu_box = page.locator("div").filter(has_text=self.nome_usuario).last
            botao_lixeira = meu_box.locator('button:has([data-testid="DeleteForeverIcon"])')
            
            if botao_lixeira.is_visible(timeout=5000):
                botao_lixeira.click(force=True)
                # No modal, clica no botão "Apagar"
                btn_confirmar = page.locator('button:has-text("Apagar")').last
                btn_confirmar.wait_for(state="visible", timeout=3000)
                btn_confirmar.click()
                print(f"[{self.navegador_tipo.upper()}] 🗑️ Removido.")
        except:
            pass 

    def realizar_comentario(self, page):
        try:
            editor_selector = ".ql-editor"
            page.wait_for_selector(editor_selector, timeout=10000)
            msg = self.gerador.obter_comentario("GERAL")
            
            # Injeta o texto instantaneamente (Correção da f-string aqui)
            js_code = """
            (args) => {
                const el = document.querySelector(args.sel);
                if (el) {
                    el.innerHTML = "<p>" + args.texto + "</p>";
                    el.dispatchEvent(new Event("input", { bubbles: true }));
                }
            }
            """
            page.evaluate(js_code, {"sel": editor_selector, "texto": msg})
            
            page.focus(editor_selector)
            page.keyboard.press("Space") 
            time.sleep(1)
            page.locator('button:has-text("Enviar")').click(force=True)
            print(f"[{self.navegador_tipo.upper()}] ✍️ Postado.")
            
            self.apagar_meu_comentario(page)
        except Exception as e:
            print(f"[{self.navegador_tipo.upper()}] ⚠️ Erro: {e}")
            page.reload()

    def iniciar(self, total=50):
        with sync_playwright() as p:
            # Seleciona o motor do navegador
            browser_engine = getattr(p, self.navegador_tipo)
            browser = browser_engine.launch(headless=False)
            
            if os.path.exists(self.session_file):
                context = browser.new_context(storage_state=self.session_file)
            else:
                context = browser.new_context()

            page = context.new_page()
            try:
                print(f"[{self.navegador_tipo.upper()}] Abrindo canal...")
                page.goto(self.url_canal, wait_until="domcontentloaded")
                time.sleep(5)

                if "canais" not in page.url:
                    page.goto("https://semanapedagogica.cadernovirtual.com.br/aluno/")
                    page.locator('input').first.fill(self.usuario)
                    page.locator('input[type="password"]').fill(self.senha)
                    page.click('button:has-text("Entrar")')
                    page.wait_for_url("**/canais/**", timeout=60000)
                    context.storage_state(path=self.session_file)

                for i in range(total):
                    print(f"[{self.navegador_tipo.upper()}] Moeda {i+1}/{total}")
                    page.evaluate("window.scrollTo(0, 600)")
                    self.realizar_comentario(page)
                    time.sleep(random.randint(2, 4))
            finally:
                browser.close()

def rodar_instancia(usuario, senha, tipo):
    try:
        bot = CanalPontuacaoBot(usuario, senha, tipo)
        bot.iniciar(total=50)
    except Exception as e:
        print(f"❌ Falha crítica no {tipo}: {e}")

if __name__ == "__main__":
    USER = "75359006153"
    PASS = "123"

    # Criando as duas instâncias em Threads separadas
    t1 = threading.Thread(target=rodar_instancia, args=(USER, PASS, "chromium"))
    t2 = threading.Thread(target=rodar_instancia, args=(USER, PASS, "firefox"))

    t1.start()
    t2.start()

    t1.join()
    t2.join()
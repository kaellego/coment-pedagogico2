import time
import random
import os
import threading
from playwright.sync_api import sync_playwright
from ai_engine import GeradorManual

class CadernoVirtualBot:
    def __init__(self, usuario, senha, browser_type):
        self.gerador = GeradorManual()
        self.usuario = usuario
        self.senha = senha
        self.browser_type = browser_type  
        self.nome_usuario = "WELLINGTON SOARES DE MORAES"
        self.session_file = f"sessao_{browser_type}.json"
        self.url_social = "https://semanapedagogica.cadernovirtual.com.br/aluno/social"

    def apagar_ultima_postagem(self, page):
        try:
            # Localiza o botão de opções da postagem no topo
            btn_opcoes = page.locator('button:has([data-testid="MoreVertIcon"]), button[aria-label*="settings"]').first
            btn_opcoes.wait_for(state="visible", timeout=3000)
            btn_opcoes.click()

            # Seleciona excluir
            page.wait_for_selector('text="Excluir", text="Apagar"', timeout=3000)
            page.locator('text="Excluir", text="Apagar"').first.click()

            # Confirma no modal
            btn_confirmar = page.locator('button:has-text("Apagar"), button:has-text("Sim"), button:has-text("Confirmar")').last
            btn_confirmar.click(timeout=3000)
            print(f"✅ [{self.browser_type.upper()}] Limpeza concluída.")
        except:
            pass

    def postar_comentario(self, page, tema):
        editor_selector = ".ql-editor"
        page.wait_for_selector('[data-testid="TextFieldsIcon"]', timeout=15000)
        page.click('[data-testid="TextFieldsIcon"]', force=True)
        
        page.wait_for_selector(editor_selector, state="visible")
        msg = self.gerador.obter_comentario(tema)
        
        # Preenchimento
        page.click(editor_selector)
        page.keyboard.press("Control+A")
        page.keyboard.press("Backspace")
        page.keyboard.type(msg, delay=10)
        
        # Fundo aleatório
        page.locator('id=gallery_miniature_image').nth(random.randint(0, 5)).click()

        page.click('button:has-text("Salvar")')
        page.wait_for_selector(editor_selector, state="hidden", timeout=15000)
        
        print(f"💰 [{self.browser_type.upper()}] Moeda registrada!")
        time.sleep(3) 
        self.apagar_ultima_postagem(page)

    def rodar(self, total):
        # Escalonar o início
        atraso = {"chromium": 0, "firefox": 15, "msedge": 30}
        time.sleep(atraso.get(self.browser_type, 0))

        with sync_playwright() as p:
            if self.browser_type == "msedge":
                browser = p.chromium.launch(headless=False, channel="msedge")
            elif self.browser_type == "firefox":
                browser = p.firefox.launch(headless=False)
            else:
                browser = p.chromium.launch(headless=False)

            if os.path.exists(self.session_file):
                context = browser.new_context(storage_state=self.session_file)
            else:
                context = browser.new_context()

            page = context.new_page()
            
            try:
                page.goto(self.url_social, wait_until="domcontentloaded")
                time.sleep(5)

                if "social" not in page.url:
                    print(f"🔑 [{self.browser_type.upper()}] Login...")
                    page.goto("https://semanapedagogica.cadernovirtual.com.br/aluno/")
                    page.locator('input').first.fill(self.usuario)
                    page.locator('input[type="password"]').fill(self.senha)
                    page.click('button:has-text("Entrar")')
                    page.wait_for_url("**/social", timeout=60000)
                    context.storage_state(path=self.session_file)

                for i in range(total):
                    print(f"🚀 [{self.browser_type.upper()}] Ciclo {i+1}/{total}")
                    try:
                        self.postar_comentario(page, "GERAL")
                    except:
                        page.reload()
                    
                    time.sleep(random.randint(2, 4))
            finally:
                browser.close()

def iniciar_bot(user, password, b_type):
    bot = CadernoVirtualBot(user, password, b_type)
    bot.rodar(total=200)

if __name__ == "__main__":
    USER_INFO = ("75359006153", "123")
    
    threads = [
        threading.Thread(target=iniciar_bot, args=(*USER_INFO, "chromium")),
        threading.Thread(target=iniciar_bot, args=(*USER_INFO, "firefox")),
        threading.Thread(target=iniciar_bot, args=(*USER_INFO, "msedge"))
    ]

    for t in threads: t.start()
    for t in threads: t.join()
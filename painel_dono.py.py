import sqlite3, datetime, random, string, os, threading
from flask import Flask, request, jsonify

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), 'fazmenu_servidor.db')

# --- BANCO DE DADOS ---
def conectar():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute('CREATE TABLE IF NOT EXISTS keys (id INTEGER PRIMARY KEY, codigo TEXT, expiracao TEXT, status TEXT)')
    conn.commit()
    return conn

# --- SERVIDOR (FLASK) ---
@app.route('/login', methods=['GET'])
def login():
    key = request.args.get('key')
    conn = conectar()
    res = conn.execute('SELECT expiracao, status FROM keys WHERE codigo = ?', (key,)).fetchone()
    conn.close()
    
    if res:
        exp_str, status = res
        expira = datetime.datetime.strptime(exp_str, "%Y-%m-%d %H:%M:%S")
        if status == "ATIVA" and datetime.datetime.now() < expira:
            return jsonify({"status": "sucesso", "msg": "Acesso Liberado", "expira": exp_str})
    return jsonify({"status": "erro", "msg": "Key Invalida ou Expirada"})

def rodar_servidor():
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)

# --- MENU DO DONO ---
def menu_dono():
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        print("="*40); print("    FAZMENU STUDIO - PAINEL ONLINE"); print("="*40)
        print("[1] Gerar Key (Minutos)  [2] Ver Keys  [0] Sair")
        op = input("\nEscolha: ")
        
        if op == '1':
            v = int(input("Minutos: "))
            key = "FAZ-" + ''.join(random.choice(string.ascii_uppercase + string.digits) for _ in range(8))
            exp = (datetime.datetime.now() + datetime.timedelta(minutes=v)).strftime("%Y-%m-%d %H:%M:%S")
            conn = conectar()
            conn.execute('INSERT INTO keys (codigo, expiracao, status) VALUES (?, ?, "ATIVA")', (key, exp))
            conn.commit(); conn.close()
            print(f"\n✅ KEY: {key} (Vence: {exp})")
            input("\n[ENTER] para voltar...")
        elif op == '2':
            conn = conectar()
            for l in conn.execute('SELECT * FROM keys').fetchall(): print(l)
            conn.close(); input("\n[ENTER]...")
        elif op == '0': os._exit(0)

if __name__ == '__main__':
    conectar().close()
    # Inicia o servidor em uma thread separada para o menu funcionar junto
    threading.Thread(target=rodar_servidor, daemon=True).start()
    menu_dono()
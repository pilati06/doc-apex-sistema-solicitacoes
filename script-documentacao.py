import requests
import pandas as pd
import os

# Endpoints base
BASE_URL = "https://gdedafbc32a43ee-dcuel.adb.sa-vinhedo-1.oraclecloudapps.com/ords/dcuel/documentacao"
# Caminho da pasta onde o script está
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Caminho completo para o README.md na mesma pasta do script
readme_path = os.path.join(BASE_DIR, "README.md")

ENDPOINTS = {
    "Páginas": f"{BASE_URL}/paginas",
    "Itens": f"{BASE_URL}/itens/{{page_id}}",
    "Regiões": f"{BASE_URL}/regioes/{{page_id}}",
    "Processos": f"{BASE_URL}/processos/{{page_id}}",
    "Validações:": f"{BASE_URL}/validacoes/{{page_id}}",
    "Ações Dinâmicas": f"{BASE_URL}/acoesdinamicas/{{page_id}}",
}

def fetch_json(url):
    r = requests.get(url)
    r.raise_for_status()
    return r.json()

def json_to_md_table(title, items):
    """Converte lista de dicionários em tabela Markdown sem pandas"""
    if not items:
        return f"## {title}\n\n_Não há registros_\n"

    # Cabeçalhos
    headers = list(items[0].keys())
    table = ["| " + " | ".join(headers) + " |",
             "| " + " | ".join(["---"] * len(headers)) + " |"]

    # Linhas
    for item in items:
        row = []
        for h in headers:
            val = str(item.get(h, ""))
            # 🔥 Sanitize: remove quebras de linha
            val = val.replace("\n", "\\n").replace("\r", "")
            # Também pode escapar pipe para não quebrar tabela
            val = val.replace("|", "\\|")
            row.append(val)
        table.append("| " + " | ".join(row) + " |")

    return f"## {title}\n\n" + "\n".join(table) + "\n"

def main():
    md_content = "# Documentação do Sistema\n\n"

    # Buscar páginas
    paginas_data = fetch_json(ENDPOINTS["Páginas"])
    paginas = paginas_data.get("items", [])
    md_content += json_to_md_table("Páginas", paginas)

    # Criar mapa id -> nome
    page_names = {p["page_id"]: p.get("page_name", f"Página {p['page_id']}") for p in paginas if "page_id" in p}

    # Iterar pelas páginas
     # Iterar pelas páginas
    for page in paginas:
        page_id = page.get("page_id")
        if not page_id:
            continue
        page_name = page_names.get(page_id, f"Página {page_id}")

        # 🔥 separador visual
        md_content += f"\n\n# Página {page_name} (ID {page_id})\n\n---\n\n"

        for section in ["Itens", "Regiões", "Processos", "Validações:", "Ações Dinâmicas"]:
            url = ENDPOINTS[section].format(page_id=page_id)
            data = fetch_json(url)
            items = data.get("items", [])
            md_content += json_to_md_table(section, items)

    # Salvar na mesma pasta do script
    base_dir = os.path.dirname(os.path.abspath(__file__))
    readme_path = os.path.join(base_dir, "README.md")

    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(md_content)

    print(f"README.md gerado em: {readme_path}")

if __name__ == "__main__":
    main()
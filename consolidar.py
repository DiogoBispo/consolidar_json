import os
import json
import argparse
import sys
import re
from rich import print
from rich.tree import Tree
from rich.console import Console
from rich.panel import Panel

console = Console()


# ======================================================
# 🔧 AUTO-CORREÇÃO LEVE (Modo A)
# ======================================================
def safe_autofix_json(raw):
    """
    Correções leves e seguras:
    - Remove comentários
    - Remove vírgulas finais
    - Troca aspas simples quando seguro
    - Remove caracteres invisíveis
    - Remove vírgula inicial
    """
    fixed = raw

    # Remover comentários // e /* */
    fixed = re.sub(r"//.*?$", "", fixed, flags=re.MULTILINE)
    fixed = re.sub(r"/\*.*?\*/", "", fixed, flags=re.DOTALL)

    # Remover trailing comma antes de } ou ]
    fixed = re.sub(r",\s*(})", r"\1", fixed)
    fixed = re.sub(r",\s*(\])", r"\1", fixed)

    # Aspas simples em chaves → "chave":
    fixed = re.sub(r"'(\w+)'\s*:", r'"\1":', fixed)

    # Aspas simples em valores simples → "valor"
    fixed = re.sub(r":\s*'([^']*)'", r': "\1"', fixed)

    # Remover caracteres invisíveis / controle
    fixed = re.sub(r"[\x00-\x1F\x7F]", "", fixed)

    # Remover vírgula inicial
    fixed = re.sub(r"{\s*,", "{", fixed)
    fixed = re.sub(r"\[\s*,", "[", fixed)

    # Testar se ficou válido
    try:
        return json.loads(fixed)
    except Exception:
        return None


# ======================================================
# 🔁 DEEP MERGE
# ======================================================
def deep_merge(base, new):
    for key, value in new.items():
        if (
            key in base
            and isinstance(base[key], dict)
            and isinstance(value, dict)
        ):
            deep_merge(base[key], value)
        else:
            base[key] = value
    return base


# ======================================================
# 📦 JSON vazio?
# ======================================================
def is_json_empty(data):
    if data is None:
        return True
    if isinstance(data, (list, dict)) and len(data) == 0:
        return True
    if data == "" or data == " ":
        return True
    return False


# ======================================================
# 📁 PROCESSAR UMA PASTA COMPLETA
# ======================================================
def consolidate_folder_jsons(folder_path, folder_name):

    consolidated = {}
    tree = Tree(f"[bold cyan]📁 Pasta: {folder_name}[/]")

    json_files_found = False

    for file in os.listdir(folder_path):

        # Ignorar arquivos irrelevantes
        if file == "metadata.json":
            continue
        if file.endswith("_final.json"):
            continue
        if not file.endswith(".json"):
            continue

        json_files_found = True

        file_path = os.path.join(folder_path, file)
        subtitle = os.path.splitext(file)[0]

        branch = tree.add(f"[yellow]📄 {file}[/]")

        # Arquivo vazio (0 bytes)
        if os.path.getsize(file_path) == 0:
            branch.add("[yellow]⚠️ Ignorado (arquivo vazio 0 bytes)[/]")
            continue

        # Ler conteúdo bruto
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                raw = f.read().strip()
        except Exception as e:
            branch.add(f"[red]❌ Erro ao abrir arquivo: {e}[/]")
            continue

        if raw in ("", "null", "{}", "[]"):
            branch.add("[yellow]⚠️ Ignorado (JSON vazio)[/]")
            continue

        # Tentar carregar JSON
        try:
            data = json.loads(raw)

        except json.JSONDecodeError:
            branch.add("[yellow]⚠️ JSON inválido — tentando correção leve...[/]")

            fixed = safe_autofix_json(raw)

            if fixed is not None:
                branch.add("[green]✔️ Correção aplicada com sucesso[/]")
                data = fixed
            else:
                branch.add("[red]❌ Correção falhou — arquivo ignorado[/]")
                continue

        except Exception as e:
            branch.add(f"[red]❌ Erro inesperado ao carregar JSON: {e}[/]")
            continue

        # JSON vazio após correção?
        if is_json_empty(data):
            branch.add("[yellow]⚠️ Ignorado (JSON vazio após correção)[/]")
            continue

        # Merge profundo
        if subtitle in consolidated:
            consolidated[subtitle] = deep_merge(consolidated[subtitle], data)
            branch.add("[green]🔄 Merge profundo aplicado[/]")
        else:
            consolidated[subtitle] = data
            branch.add("[green]✔️ Adicionado[/]")

    if not json_files_found:
        console.print(f"[yellow]⚠️ Nenhum JSON encontrado em {folder_path}\n[/]")
        return None

    # Criar arquivo final dentro da pasta
    output_file = os.path.join(folder_path, f"{folder_name}_final.json")
    final_json = {folder_name: consolidated}

    try:
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(final_json, f, ensure_ascii=False, indent=2)
    except Exception as e:
        console.print(
            Panel.fit(
                f"[red]❌ Erro ao salvar arquivo final[/]\n"
                f"[white]{output_file}\nMensagem: {e}",
                title="[red]Erro[/]"
            )
        )
        return None

    tree.add(f"[bold green]💾 Criado: {output_file}[/]")
    console.print(tree)
    return output_file


# ======================================================
# 🚀 FUNÇÃO PRINCIPAL (MODO NORMAL + MODO RECURSIVO)
# ======================================================
def consolidate_jsons(base_dir, recursive=False):
    if not os.path.isdir(base_dir):
        print(f"[red]❌ Diretório inválido: '{base_dir}'[/]")
        sys.exit(1)

    console.print(f"\n[bold cyan]🔍 Diretório base: {base_dir}[/]\n")

    # =============================
    # MODO RECURSIVO
    # =============================
    if recursive:
        console.print("[blue]🔁 Modo recursivo ativado — todas as subpastas serão processadas\n[/]")

        for root, dirs, files in os.walk(base_dir):

            # Verifica JSONs válidos dentro da pasta
            json_files = [
                f for f in files
                if f.endswith(".json")
                and f != "metadata.json"
                and not f.endswith("_final.json")
            ]

            if not json_files:
                console.print(f"[dim]⏭️ Ignorado (sem JSON válido): {root}[/]")
                continue

            folder_name = os.path.basename(root)

            console.print(f"[cyan]🔍 Encontrado JSON válido em:[/] {root}")

            consolidate_folder_jsons(root, folder_name)

    # =============================
    # MODO NORMAL (apenas subpastas diretas)
    # =============================
    else:
        console.print("[yellow]➡️ Modo padrão — apenas subpastas diretas\n[/]")

        for folder in os.listdir(base_dir):
            folder_path = os.path.join(base_dir, folder)

            if os.path.isdir(folder_path):
                consolidate_folder_jsons(folder_path, folder)

    console.print("\n[bold green]🔥 Finalizado com sucesso![/]\n")


# ======================================================
# 🖥️ CLI
# ======================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Consolida JSONs por pasta (deep merge + auto-correção leve + logs coloridos)."
    )

    parser.add_argument("--dir", "-d", required=True,
        help="Diretório contendo as pastas com arquivos JSON.")

    parser.add_argument("--recursive", "-r", action="store_true",
        help="Processar todas as subpastas recursivamente.")

    args = parser.parse_args()

    consolidate_jsons(args.dir, recursive=args.recursive)


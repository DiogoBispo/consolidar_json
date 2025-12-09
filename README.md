---

#  **Consolidar JSON — Ferramenta de Processamento e Correção Automática**

O **Consolidar JSON** é um utilitário Python avançado para organizar, corrigir e consolidar múltiplos arquivos JSON distribuídos em diversas pastas.
É ideal para projetos de dados, ETLs, crawlers e pipelines que geram muitos arquivos fragmentados.

---

##  **Principais Funcionalidades**

###  Consolidação automática por pasta

Cada pasta é processada e recebe um arquivo final no formato:

```
nome_da_pasta_final.json
```

O conteúdo consolidado é organizado como:

```json
{
  "nome_da_pasta": {
    "arquivo1": {...},
    "arquivo2": {...}
  }
}
```

---

###  Modo Recursivo

Processa automaticamente todas as subpastas:

```
python consolidar.py --dir data/ --recursive
```

---

###  Auto-correção de JSON (Modo Seguro)

O software identifica JSONs inválidos e aplica correções leves:

* remoção de comentários
* correção de vírgulas finais
* troca segura de aspas simples → aspas duplas
* remoção de caracteres invisíveis
* ajuste de vírgulas iniciais

Se a correção não for possível, o arquivo é ignorado com log claro.

---

###  Ignora arquivos desnecessários

* `metadata.json`
* arquivos já consolidados (`*_final.json`)
* arquivos vazios
* JSONs vazios ou inválidos não recuperáveis

---

###  Deep Merge

Se dois arquivos têm o mesmo “subtítulo” (nome do arquivo), o conteúdo é mesclado profundamente.

---

###  Logs coloridos e estruturados

Com `rich`, todas as ações são exibidas de forma clara e visual, incluindo:

* pastas processadas
* arquivos adicionados
* correções aplicadas
* erros encontrados
* JSONs ignorados

---

## **Como usar**

### Consolidar apenas subpastas diretas:

```
python consolidar.py --dir data/
```

### Consolidar recursivamente todas as pastas:

```
python consolidar.py --dir data/ --recursive
```

---

## Estrutura de saída

Após a execução, cada pasta contendo JSONs recebe automaticamente um arquivo:

```
pasta_final.json
```

Exemplo:

```
data/alimentacao/
   arroz.json
   feijao.json
   oleo.json
   alimentacao_final.json  ← gerado automaticamente
```

---

## Requisitos

* Python 3.8+
* Biblioteca:

  ```
  pip install rich
  ```

---

## Resumo

Este utilitário é ideal para ambientes onde muitos arquivos JSON são gerados separadamente.
Ele:

* organiza
* corrige
* valida
* mescla
* consolida

Tudo automaticamente.

Simples. Inteligente. Robusto.



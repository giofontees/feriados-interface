import tkinter as tk
from tkinter import filedialog, messagebox
import requests
import PyPDF2
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm



def ler_datas_pdf(caminho_pdf):
    datas = []
    with open(caminho_pdf, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        texto = ""

        for page in reader.pages:
            texto += page.extract_text()

        for linha in texto.splitlines():
            linha = linha.strip()
            if linha[:4].isdigit():   
                datas.append(linha)

    return datas



def pegar_feriados(ano, pais):
    url = f"https://date.nager.at/api/v3/PublicHolidays/{ano}/{pais}"

    try:
        response = requests.get(url)
        if response.status_code != 200:
            messagebox.showerror("Erro", f"Erro na API: {response.status_code}")
            return None
        return response.json()

    except Exception as e:
        messagebox.showerror("Erro", f"Falha ao acessar API:\n{e}")
        return None



def gerar_pdf(feriados):
    doc = SimpleDocTemplate("feriados_encontrados.pdf")
    styles = getSampleStyleSheet()
    story = []

    # Título sem <br>
    story.append(Paragraph("<b>Feriados encontrados:</b>", styles["Title"]))
    story.append(Spacer(1, 0.5 * cm))  # espaçamento bonito

    if not feriados:
        story.append(Paragraph("Nenhuma data do PDF é um feriado.", styles["Normal"]))
    else:
        for f in feriados:
            texto = f"{f['date']} – {f['localName']} ({f['name']})"
            story.append(Paragraph(texto, styles["Normal"]))
            story.append(Spacer(1, 0.3 * cm))

    doc.build(story)
    messagebox.showinfo("PDF gerado", "Criado: feriados_encontrados.pdf")




def executar():
    ano = entry_ano.get().strip()
    pais = entry_pais.get().strip().upper()
    caminho_pdf = entry_pdf.get().strip()

    if not ano or not pais or not caminho_pdf:
        messagebox.showwarning("Atenção", "Preencha todos os campos!")
        return

    datas_pdf = ler_datas_pdf(caminho_pdf)
    feriados_api = pegar_feriados(ano, pais)

    if feriados_api is None:
        return

    feriados_encontrados = [
        f for f in feriados_api if f["date"] in datas_pdf
    ]

    gerar_pdf(feriados_encontrados)



def escolher_pdf():
    caminho = filedialog.askopenfilename(
        title="Escolher PDF",
        filetypes=[("PDF", "*.pdf")]
    )
    if caminho:
        entry_pdf.delete(0, tk.END)
        entry_pdf.insert(0, caminho)



root = tk.Tk()
root.title("Verificador de Feriados")
root.geometry("330x240")

tk.Label(root, text="Ano (ex: 2025)").pack()
entry_ano = tk.Entry(root)
entry_ano.pack()

tk.Label(root, text="País (código ISO-2, ex: BR)").pack()
entry_pais = tk.Entry(root)
entry_pais.pack()

tk.Label(root, text="PDF com datas").pack()
frame = tk.Frame(root)
frame.pack()

entry_pdf = tk.Entry(frame, width=23)
entry_pdf.pack(side="left")

btn_escolher = tk.Button(frame, text="📄", command=escolher_pdf)
btn_escolher.pack(side="left")

tk.Button(root, text="Gerar PDF de Feriados", command=executar).pack(pady=20)

root.mainloop()

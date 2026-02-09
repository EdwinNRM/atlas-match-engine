import uvicorn

if __name__ == "__main__":
    # Força a execução na porta 8001 com reload ativado
    print("🚀 Iniciando Atlas Match Engine na porta 8001...")
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)

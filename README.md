![Quest Z — Xenoverse 1 para Windows](banner.svg)

# Quest Z

Desenvolvido por **baziels**.

Ferramenta independente para as missões paralelas offline de **Dragon Ball Xenoverse 1**.

**No modo Completo, basta vencer a missão paralela normalmente para ganhar Rank Z e todos os itens, sem cumprir requisitos especiais.** Isso inclui os trajes completos e as técnicas da missão. Você pode vencer sem ativar a luta extra ou bater uma meta de tempo opcional.

A prévia compacta mostra uma linha por traje para deixar espaço para as técnicas.

## Como usar

1. Na seção **Releases** do GitHub, baixe o ZIP para Windows e extraia os arquivos.
2. Abra **QuestZ.exe**. Se necessário, clique em **Escolher pasta** e selecione a pasta que contém DBXV.exe e data2.cpk.
3. Escolha **Completo** e clique em **Aplicar modo** fora de combate. Se o jogo estiver fechado, o aplicativo solicita a abertura pela Steam.
4. Aguarde a confirmação em verde. Entre nas missões paralelas offline. Se a lista já estava aberta, saia e entre de novo.

| Modo | Rank Z ao vencer | Trajes | Prévia |
| --- | --- | --- | --- |
| Completo | Sim | Todas as peças | Uma linha por traje |
| Detalhado | Sim | Todas as peças | Uma linha por peça |
| Clássico | Sim | Sorteio original de peças | Original |
| Só chances | Original | Sorteio original de peças | Original |

No modo **Só chances**, a probabilidade de receber cada recompensa identificada sobe para 100%, mas você ainda precisa cumprir as condições originais para liberá-la.

## Sessão e progresso

Use apenas offline. O aplicativo não verifica se o jogador está online. Faça uma cópia do seu save antes de experimentar. Evite outros mods que alterem as mesmas missões.

O Quest Z lê um trecho do pacote original e modifica os dados das missões na memória do jogo. **Restaurar originais** reverte os parâmetros da sessão. Fechar o jogo também encerra o efeito. Fechar apenas o Quest Z mantém o modo aplicado. O progresso e os itens que o próprio jogo já salvou permanecem.

## Compatibilidade

Testado no Windows com Xenoverse 1 para Steam, versão 1.08.00. A ferramenta confere a assinatura SHA-256 do trecho esperado de data2.cpk. Outras versões ou pacotes modificados podem ser recusados. Não inclui arquivos do jogo. A pasta escolhida manualmente fica em `%LOCALAPPDATA%\QuestZ\game.txt`.

- **Pacote incompatível** — confira a instalação selecionada e use o pacote original compatível.
- **Tabela não encontrada** — aguarde a tela inicial e aplique novamente. Se persistir, reinicie o jogo sem outros mods.
- **Acesso negado** — abra o jogo e o aplicativo com o mesmo usuário e nível de permissão.

## Desenvolvimento

Use Python 3.12 x64 com Tk no Windows. Para executar a interface pelo código, use `python app.py`. Para rodar os testes e gerar o executável no PowerShell, use um ambiente virtual ativo e execute

```powershell
python -m unittest -v
python -m pip install -r requirements-build.txt
.\build.ps1
```

O resultado fica em `dist\QuestZ.exe`. Os testes usam dados sintéticos e uma verificação opcional de leitura da instalação local. Eles não exigem uma partida aberta.

Projeto de fãs sem vínculo com os titulares do jogo. Ao relatar um problema, informe a versão do jogo, o modo e o número da missão. Evite enviar saves ou arquivos do jogo.

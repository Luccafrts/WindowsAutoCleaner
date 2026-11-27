# Windows Auto Cleaner

Aplicativo gratuito para Windows desenvolvido em Python. O Windows Auto
Cleaner permite analisar e limpar arquivos temporários dos perfis de
usuário, configurar limpezas agendadas e consultar o histórico das
execuções por meio de uma interface gráfica.

## Recursos

-   **Interface gráfica:** navegação por páginas para Início,
    Agendamento, Limpeza manual e Histórico.
-   **Limpeza manual:** permite simular a limpeza ou executar a exclusão
    dos arquivos temporários.
-   **Agendamento automático:** configura os dias e o horário em que a
    limpeza será executada pelo Agendador de Tarefas do Windows.
-   **Histórico de execuções:** registra informações sobre arquivos
    encontrados, arquivos excluídos, espaço liberado e ocorrências
    durante a limpeza.
-   **Suporte a vários perfis:** a rotina agendada pode processar as
    pastas Temp dos perfis de usuário existentes no computador.
-   **Interface sem janela de terminal:** o aplicativo pode ser iniciado
    sem exibir o console do Python.

## Requisitos

-   Windows 10 ou Windows 11.
-   Para executar pelo código-fonte: Python 3.10 ou superior.
-   Permissão de administrador para configurar a tarefa agendada e
    executar operações que exijam elevação.

## Como baixar

Acesse a página **Releases** deste repositório e baixe o instalador mais
recente:

**[Baixar Windows Auto Cleaner](../../releases/latest)**

Se ainda não houver uma versão publicada na seção Releases, consulte a
seção [Executar pelo código-fonte](#executar-pelo-código-fonte).

## Instalação

1.  Baixe o instalador `WindowsAutoCleaner.exe` na página de Releases.
2.  Execute o arquivo.
3.  Autorize a solicitação do Windows (UAC), quando aparecer.
4.  Siga as instruções apresentadas pelo programa.

A configuração do agendamento é feita pela própria interface do
aplicativo. Para alterar os dias ou o horário, abra a página
**Agendamento**, ajuste as opções e salve a configuração.

> **Aviso:** o executável pode não possuir assinatura digital. Por isso,
> o Windows SmartScreen ou o antivírus pode exibir um alerta. Baixe o
> programa somente pela página oficial de Releases deste repositório e
> verifique os arquivos antes de executá-los.

## Executar pelo código-fonte

1.  Instale o Python.

2.  Clone este repositório:

    ``` powershell
    git clone https://github.com/SEU_USUARIO/WindowsAutoCleaner.git
    ```

3.  Entre na pasta do projeto:

    ``` powershell
    cd WindowsAutoCleaner
    ```

4.  Instale as dependências do projeto, caso exista um arquivo
    `requirements.txt`:

    ``` powershell
    pip install -r requirements.txt
    ```

5.  Inicie a interface:

    ``` powershell
    pythonw src\interface\app.py
    ```

Para executar pelo terminal e visualizar mensagens de diagnóstico, use:

``` powershell
python src\interface\app.py
```

> Substitua `SEU_USUARIO` pelo nome da sua conta do GitHub. Se o projeto
> não tiver `requirements.txt`, instale as dependências indicadas na
> configuração do projeto.

## Segurança e funcionamento

Como o programa remove arquivos, a limpeza foi projetada para agir de
forma conservadora:

-   **Simulação antes da exclusão:** utilize o modo de simulação para
    conferir o que seria removido antes de executar uma limpeza real.
-   **Arquivos temporários:** a limpeza é direcionada às pastas Temp dos
    perfis de usuário.
-   **Links e junctions:** links simbólicos e pontos de nova análise
    (reparse points) devem ser ignorados para evitar alcançar conteúdo
    fora da pasta de destino.
-   **Arquivos em uso:** arquivos que não podem ser removidos, por
    estarem em uso ou inacessíveis, são ignorados.
-   **Histórico:** as execuções são registradas para permitir consultar
    os resultados posteriormente.

A tarefa agendada pode ser executada com a conta `SYSTEM`, permitindo
que a rotina alcance as pastas temporárias de diferentes usuários. Por
esse motivo, revise as configurações e teste a simulação antes de
habilitar a limpeza automática em computadores importantes.

## Dados e registros

O aplicativo mantém registros locais de execução. Em instalações que
utilizam os caminhos padrão do Windows, os dados são armazenados em:

``` text
C:\ProgramData\WindowsAutoCleaner\Logs\
```

O histórico da interface é armazenado em `history.jsonl`. Os registros
podem conter informações sobre as operações realizadas, mas não devem
incluir conteúdo dos arquivos removidos.

## Estrutura do projeto

``` text
WindowsAutoCleaner/
├── src/
│   ├── main.py
│   ├── cleaner.py
│   ├── profiles.py
│   ├── installer.py
│   ├── history.py
│   └── interface/
│       ├── app.py
│       └── translations.py
└── README.md
```

## Contribuições

Sugestões, relatos de bugs e melhorias são bem-vindos. Abra uma
**Issue** neste repositório para relatar um problema ou propor uma
melhoria.

## Licença

A licença do projeto deve ser definida pelo mantenedor. Até que um
arquivo `LICENSE` seja incluído no repositório, não presuma que o código
esteja liberado para redistribuição ou modificação.

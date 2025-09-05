from __future__ import annotations
import pandas as pd
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime


# Índices fixos das colunas (0-based) -> A..J
COL_VALOR = 0
COL_NATUREZA = 1
COL_CODREDUZIDO = 2           # (não é usado diretamente nas contas)
COL_DEBITO = 3
COL_CREDITO = 4
COL_COD_HIST = 5
COL_COMP_HIST = 6
COL_DATA = 7
COL_CC = 8
COL_PROJ = 9                  # opcional

def is_empty(v) -> bool:
    return pd.isna(v) or str(v).strip() == ""

def fmt_proj(v) -> str:
    """Inteiro sem casas (se vazio -> ''), preservando zeros à esquerda."""
    if is_empty(v):
        return ""
    
    # Converte para string e remove espaços
    str_val = str(v).strip()
    
    # Remove apenas pontos, mas mantém zeros à esquerda
    # Usamos replace para remover apenas pontos, não outros caracteres
    cleaned_val = str_val.replace('.', '')
    
    # Verifica se o resultado contém apenas dígitos
    if cleaned_val.isdigit():
        return cleaned_val
def fmt_int(v) -> str:
    """Inteiro sem casas (se vazio -> '')."""
    if is_empty(v):
        return ""
    # usa Decimal para evitar 1034.0 -> 1034 e erros de float
    try:
        d = Decimal(str(v)).to_integral_value(rounding=ROUND_HALF_UP)
        return str(d)
    except Exception:
        # fallback seguro
        return str(int(float(v)))

def fmt_money(v) -> str:
    """Valor contábil com 2 casas (se vazio -> '')."""
    if is_empty(v):
        return ""
    d = Decimal(str(v)).quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
    return f"{d}"  # já vem com 2 casas, ex: 3732.00

def fmt_str(v) -> str:
    """String limpa (se vazio -> '')."""
    return "" if is_empty(v) else str(v)

def fmt_date_yyyymmdd(v) -> str:
    if is_empty(v):
        return ""
    if isinstance(v, (pd.Timestamp, datetime)):
        dt = v.to_pydatetime() if isinstance(v, pd.Timestamp) else v
    else:
        dt = pd.to_datetime(v, dayfirst=True, errors="coerce")
        if pd.isna(dt):
            return ""
        dt = dt.to_pydatetime()
    return dt.strftime("%Y%m%d")

def fmt_date_yyyymm(v) -> str:
    s = fmt_date_yyyymmdd(v)
    return s[:6] if s else ""


class TransformadorPlanilha:
    def __init__(self, arquivo_excel: str, codigo_lote: str, documento_contabil: str):
        self.arquivo_excel = arquivo_excel
        self.codigo_lote = str(codigo_lote).strip()
        self.documento_contabil = str(documento_contabil).strip()
        self.df: pd.DataFrame | None = None
        self.data_base = ""
        self.competencia = ""

    def carregar_planilha(self):
        # header=0 -> linha 1 é cabeçalho; dados começam na linha 2 (como pedido)
        self.df = pd.read_excel(self.arquivo_excel, header=0)
        # normaliza a coluna de data pela POSIÇÃO (coluna H)
        col_data = pd.to_datetime(self.df.iloc[:, COL_DATA], dayfirst=True, errors="coerce")
        if col_data.isna().all():
            raise ValueError("Não consegui interpretar a coluna de Data (coluna H).")
        self.data_base = col_data.max().strftime("%Y%m%d")
        self.competencia = col_data.max().strftime("%Y%m%d")

    def _header_inicial(self) -> str:
        return (
            "[CT_LOTES]\n"
            "@SERVICO=I\n"
            "Empresa=1\n"
            f"CODIGO={self.codigo_lote}\n"
            f"NOME={self.documento_contabil}\n"
            f"DATA={self.data_base}\n"
            f"COMPETENCIA={self.competencia}\n"
            "SITUACAO=1\n"
            "ORIGEM=1\n\n"
            "[CT_DOCUMENTOS]\n"
            "@SERVICO=I\n"
            "EMPRESA=1\n"
            "FILIAL=1\n"
            "LOTE=@CT_LOTES@\n"
            f"DATA={self.data_base}\n"
            f"COMPETENCIA={self.competencia}\n"
        )

    def _footer_lotes_final(self) -> str:
        # bloco a ser adicionado APENAS no fim do arquivo, como você pediu
        return (
            "\n[CT_LOTES]\n"
            "@SERVICO=A\n"
            "*EMPRESA=1\n"
            f"*CODIGO={self.codigo_lote}\n"
            "SITUACAO=4\n"
        )

    def _linha_para_blocos(self, row: pd.Series) -> str:
        # lê por POSIÇÃO
        valor = fmt_money(row.iloc[COL_VALOR])
        natureza = fmt_str(row.iloc[COL_NATUREZA])
        conta = fmt_int(row.iloc[COL_CODREDUZIDO])
        debito = fmt_int(row.iloc[COL_DEBITO])
        credito = fmt_int(row.iloc[COL_CREDITO])
        cod_hist = fmt_int(row.iloc[COL_COD_HIST])
        comp_hist = fmt_str(row.iloc[COL_COMP_HIST])
        data_ = row.iloc[COL_DATA]
        data_em_yyyymmdd = fmt_date_yyyymmdd(data_)
        cc = fmt_str(row.iloc[COL_CC])
        proj = fmt_proj(row.iloc[COL_PROJ]).replace('.','') if COL_PROJ < len(row) else ""

        # monta campos CONTA / CONTACREDITO / CONTADEBITO vazios quando não há número
        conta_txt = f"@CODIGOREDUZIDO, VERSAO({conta}, 4)" if conta else ""
        contadebito_txt = f"@CODIGOREDUZIDO, VERSAO({debito}, 4)" if debito else ""
        contacredito_txt = f"@CODIGOREDUZIDO, VERSAO({credito}, 4)" if credito else ""
        projeto_txt = f"@CODIGOREDUZIDO({proj})" if proj else ""

        historico_txt = f"@CODIGO({cod_hist})" if cod_hist else ""

        bloco = (
            "[CT_LANCAMENTOS]\n"
            "@SERVICO=I\n"
            "EMPRESA=1\n"
            "FILIAL=1\n"
            "LOTE=@CT_LOTES@\n"
            "DOCUMENTO=@CT_DOCUMENTOS@\n"
            f"DATA={data_em_yyyymmdd}\n"
            f"COMPETENCIA={data_em_yyyymmdd}\n"
            f"DOCUMENTOCONTABIL={self.documento_contabil}\n"
            f"CONTA={conta_txt}\n"
            f"CONTADEBITO={contadebito_txt}\n"
            f"CONTACREDITO={contacredito_txt}\n"
            f"HISTORICO={historico_txt}\n"
            f"COMPLEMENTO={comp_hist}\n"
            f"VALOR={valor}\n"
            f"NATUREZA={natureza}\n"
            "LANCAMENTOGERADO=N\n"
            "CONCILIADO=N\n"
            f"DATAVENCIMENTO={data_em_yyyymmdd}\n"
            "MOEDA=3\n"
            "K_CODAGREGADO=\n"
        )

        if cc:  # só escreve o bloco de CC se houver centro de custo
            bloco += (
                "\n[CT_LANCAMENTOCC]\n"
                "@SERVICO=I\n"
                "DOCUMENTO=@CT_DOCUMENTOS@\n"
                "LANCAMENTO=@CT_LANCAMENTOS@\n"
                f"CENTROCUSTO=@ESTRUTURA({cc})\n"
                "PERCENTUAL=100\n"
                f"VALOR={valor}\n"
                f"NATUREZA={natureza}\n"
                f"PROJETO={projeto_txt}\n"
            )

        bloco += (
            "\n[CT_LANCAMENTOS]\n"
            "@SERVICO=V\n"
            "*HANDLE=@CT_LANCAMENTOS@\n"
        )
        return bloco

    def gerar_arquivo(self) -> str:
        if self.df is None:
            self.carregar_planilha()

        nome_saida = f"{self.documento_contabil}.bmq"
        with open(nome_saida, "w", encoding="utf-8") as f:
            # cabeçalho inicial
            f.write(self._header_inicial())
            f.write("\n")

            # dados (por posição; a planilha já começa na linha 2 por causa do header)
            for _, row in self.df.iterrows():
                f.write(self._linha_para_blocos(row))
                f.write("\n")

            # bloco CT_LOTES final
            f.write(self._footer_lotes_final())

        return nome_saida

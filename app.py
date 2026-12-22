                    dfc_view = dfc_view.loc[dfc_view["PRODUTO"].map(lambda x:termo_compra in normalize_name(x))]
                dfc_view = dfc_view.sort_values("DATA",ascending=False,kind="stable")
                col_export = [x for x in ["DATA","PRODUTO","STATUS","QUANTIDADE","CUSTO UNITÁRIO","CUSTO_TOTAL","ESTOQUE_ATUAL","OBSERVAÇÃO"] if x in dfc_view.columns]
                st.download_button("Exportar compras filtradas",data=csv_loja(dfc_view[col_export]),file_name="kelvin_compras.csv",mime="text/csv",key="baixar_compras")
                tamanho_compra = st.selectbox("Linhas na tabela",[25,50,100,200],index=1,key="compras_limite")
                dfc_compact = (
                    dfc_view[cols_comp]
                    .rename(
                        columns={
                            "DATA_FMT": "Data",
                            "PRODUTO": "Produto",
                            "STATUS": "Status",
                            "QUANTIDADE": "Qtd",
                            "CUSTO_UNIT_FMT": "Custo unitário",
                            "CUSTO_TOTAL_FMT": "Custo total",
                            "ESTOQUE_ATUAL": "Estoque atual",
                            "MES_ANO": "Mês/ano",
                        }
                    )
                    # Ordem pela data real já aplicada antes de formatar.
                )
                headers = ["Data", "Produto", "Status", "Qtd", "Custo unitário", "Custo total", "Estoque atual", "Mês/ano", "Abrir"]
                rows = []
                for _, r in dfc_compact.head(tamanho_compra).iterrows():
                    prod = r.get("Produto", "")
                    rows.append(
                        "<tr>"
                        + _td(_safe(r.get("Data", "")), "muted")
                        + _td(produto_cell_html(prod))
                        + _td(_safe(r.get("Status", "")))
                        + _td(_safe(r.get("Qtd", 0)))
                        + _td(_safe(r.get("Custo unitário", "")), "muted")
                        + _td(_safe(r.get("Custo total", "")), "muted")
                        + _td(_safe(r.get("Estoque atual", 0)))
                        + _td(_safe(r.get("Mês/ano", "")), "muted")
                        + _td(criar_link_lupa(prod, title="Abrir detalhes do produto"))
                        + "</tr>"
                    )
                st.markdown(_render_compact_table(rows, headers), unsafe_allow_html=True)
                st.caption(f"{len(dfc_compact)} compras encontradas; exibindo até {tamanho_compra}. O CSV contém todas as filtradas.")



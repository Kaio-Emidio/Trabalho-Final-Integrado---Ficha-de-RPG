import os

from flask import current_app, url_for


class ImagemService:
    """Guarda a foto do personagem em static/uploads/fichas/<id>.<ext>.

    Mesma ideia das capas da BibliotecaSaudeMental: o arquivo é nomeado com o
    id do registro, então não precisa de coluna no banco. Para exibir, basta
    procurar o arquivo pelo id; se não existir, usa a imagem padrão.
    """

    EXTENSOES = (".jpg", ".jpeg", ".png", ".webp", ".gif")
    PASTA = "uploads/fichas"                  # relativo à pasta static
    PADRAO = "img/anonymous-user.png"         # relativo à pasta static

    @classmethod
    def _pasta_absoluta(cls):
        return os.path.join(current_app.static_folder, *cls.PASTA.split("/"))

    @classmethod
    def _arquivos_do_id(cls, id_ficha):
        """Todos os arquivos existentes para o id (um por extensão)."""
        pasta = cls._pasta_absoluta()
        return [
            (ext, os.path.join(pasta, f"{id_ficha}{ext}"))
            for ext in cls.EXTENSOES
            if os.path.exists(os.path.join(pasta, f"{id_ficha}{ext}"))
        ]

    @classmethod
    def salvar_foto(cls, id_ficha, arquivo):
        """Salva o upload como <id>.<ext>. Retorna True se salvou."""
        if not arquivo or not arquivo.filename:
            return False

        ext = os.path.splitext(arquivo.filename)[1].lower()
        if ext not in cls.EXTENSOES:
            return False

        pasta = cls._pasta_absoluta()
        os.makedirs(pasta, exist_ok=True)

        destino = os.path.join(pasta, f"{id_ficha}{ext}")
        arquivo.save(destino)

        # Se havia foto antiga com outra extensão, remove para não conflitar
        for outra_ext, caminho in cls._arquivos_do_id(id_ficha):
            if outra_ext != ext:
                os.remove(caminho)
        return True

    @classmethod
    def caminho_foto(cls, id_ficha):
        """Caminho relativo a static (para url_for('static', filename=...))."""
        encontrados = cls._arquivos_do_id(id_ficha)
        if encontrados:
            ext, _ = encontrados[0]
            return f"{cls.PASTA}/{id_ficha}{ext}"
        return cls.PADRAO

    @classmethod
    def url_foto(cls, id_ficha):
        """URL da foto; o ?v= evita que o navegador mostre a foto antiga em cache."""
        encontrados = cls._arquivos_do_id(id_ficha)
        if not encontrados:
            return url_for("static", filename=cls.PADRAO)
        ext, caminho = encontrados[0]
        return url_for(
            "static",
            filename=f"{cls.PASTA}/{id_ficha}{ext}",
            v=int(os.path.getmtime(caminho)),
        )

    @classmethod
    def remover_foto(cls, id_ficha):
        for _, caminho in cls._arquivos_do_id(id_ficha):
            os.remove(caminho)

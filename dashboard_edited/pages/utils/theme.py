def load_theme():
    return """
    <style>

    .stApp{
        background:#0b1120;
        color:white;
    }

    section[data-testid="stSidebar"]{
        background:#111827;
    }

    .hero{
        background:linear-gradient(
            135deg,
            #2563eb,
            #7c3aed
        );

        padding:25px;
        border-radius:20px;
        margin-bottom:20px;
        color:white;
    }

    .card{
        background:rgba(
            255,
            255,
            255,
            .04
        );

        border-radius:18px;
        padding:20px;
        border:1px solid rgba(
            255,
            255,
            255,
            .08
        );
    }

    </style>
    """
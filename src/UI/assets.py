"""
Static presentation data for the UI (no Streamlit import, safe to test).

Ingredient names come from src/Data/data.py (INGREDIENTS). This file only adds
the *look* of each ingredient: emoji, calories per 100 g, a short subtitle and
(optionally) the photo used in the Stitch design.

If a photo link ever stops loading, the emoji tile underneath shows through, so
the page never breaks. To go fully offline set USE_PHOTOS = False.
"""

USE_PHOTOS = True

# name -> (emoji, kcal per 100 g, subtitle)
INGREDIENT_META = {
    "flour":   ("\U0001F33E", 364, "Durum wheat semolina"),
    "water":   ("\U0001F4A7", 0,   "Filtered spring water"),
    "eggs":    ("\U0001F95A", 143, "Pasture-raised grade A"),
    "tomato":  ("\U0001F345", 18,  "San Marzano DOP"),
    "garlic":  ("\U0001F9C4", 149, "Purple heirloom"),
    "cheese":  ("\U0001F9C0", 402, "Parmigiano Reggiano"),
    "beef":    ("\U0001F969", 250, "Grass-fed ground"),
    "pasta":   ("\U0001F35D", 131, "Tagliatelle secca"),
    "milk":    ("\U0001F95B", 42,  "Whole fresh milk"),
    "rice":    ("\U0001F35A", 130, "Long-grain white"),
    "chicken": ("\U0001F357", 165, "Free-range breast"),
    "potato":  ("\U0001F954", 77,  "Yukon gold"),
    "onion":   ("\U0001F9C5", 40,  "Yellow storage bulb"),
    "bread":   ("\U0001F35E", 265, "Rustic sourdough"),
    "oil":     ("\U0001FAD2", 884, "Extra-virgin olive oil"),
}

# Photos copied from the design export (final_design.zip -> virtual fridge screen).
INGREDIENT_PHOTOS = {
    "flour": (
        "https://lh3.googleusercontent.com/aida-public/AB6AXuCGcA8aPuo9WSv0-bd3krDQX-geIJf3T3FPqbViAdpYAKebZ5H6hF8UUdOIlqK0vv5bH_ngweoYKCtTo0DXnyWzAj2mC_bi-okxsvNY826VMALaDdUZKZQCVf-MOkzberwJ1vzigX-kpz9IzNC-DuWCrJjTeVdas0_YJj5HIpgze7i2RDQctiKQXWVIo2v7AF_zr2TGt2DQ9wtHsUaf8DDYj05ugueY_fOA8SzLAqr2"
    ),
    "water": (
        "https://lh3.googleusercontent.com/aida-public/AB6AXuBILLDcDQkduFFt7ItscTWJeei1-NWj6lqwCorLjqo9sWirOh4QhszYoZGQGZmi7GQyLIhJS-mPkqbsxMu1lY5at4dhHcRc_FPQbdIUcto9FSR_20GGSe_Hmw3tgU3Oa35oRNP9hUSbf5KDYPCNOctp6nDTJ5XNFaTwCjfn0Fz_ujtnVLlz3apGs7XCTagT-CKtL_oHwof_Fkkz2ee7kkG7P4YfZgR5c84qpAA-nK_q"
    ),
    "tomato": (
        "https://lh3.googleusercontent.com/aida-public/AB6AXuCXEx9YWzaeqY-pGKrXTh-8g1-F-90MiVUOC-8Fd0ioeeDLODA-VD9lN7zH3lfEd78YHIz7iLJK8P-GWsh3BT352J5mJf7iaIXljrks6oSXt9_BV_zYeC4Tx5ptWPJYUNXtCXrvmw617paTRXSO-9n50HFZ65w9cOj7mzzfwk6eh0pWIghsGRU4LQq3JJXc4zq2cH1371ni_HKV5I_Zc-XsckqFFZA6WrEQMd6_eZF-"
    ),
    "garlic": (
        "https://lh3.googleusercontent.com/aida-public/AB6AXuBmSrtk3dYnVGrkg-k6CUPikaM9ccVS_FsjI-4L0uQQ00x4h6nJNpAN6AMGxtrjX1Aohwl0-n0owdSMW7rXK-G3igUg8d_PDH7Vc_M7t7PDF8XlBaB48ARN8aZLgXhywDFaRjpqJkegPpTROLBl5x1v0JUyVi_x2UZOt5WQZzupmItbeXDVN_T4pzKtN2EF71CWh6b9IAtRN6eR7PQk1ejLKReW-VKqOvsw2TNT_taC"
    ),
    "cheese": (
        "https://lh3.googleusercontent.com/aida-public/AB6AXuA4dmVgEERSZQqm5ZblVao1FTyIWuJ5754uW4QvuCQIvhRwp4cBRFZn9W7BWcNmOKZnUazbTcKrZKuZAb9DEQBNO1D-WqzagVUNil7sl52uAG3TGIMSW3k7zGbUC9ktplg2U1qVXnXyAZHT7FPlFWySLcDbTcgKeUVOesPl3BzC9pdVWQPWNyLfvmaxV4A7q_wddOTZeG0pL_n4t-HJcM5amSrF9wG7Ctqsm798UsNU"
    ),
    "eggs": (
        "https://lh3.googleusercontent.com/aida-public/AB6AXuB3mKva2kG1qJmumKFp7VTicGmXDVbNgbGmpwx0ihMUY0HuqFKWNJfZhJ0rwJ71TpPgkUWRKonpstUSeTjXg7DFDGHpzJl3lpwzOEBbfrY0Mat_wY776rqpc0Dctbx_XSPFtOACyBOPz2k0qDa5Ockv_ZvDyfMpkz8oK9gTmox96hCWo77AyIby2_bHnA2u6Mpan7Esv35m34SZ66oYE_CcPTmTF0MDuenpt3B_PWjU"
    ),
    "beef": (
        "https://lh3.googleusercontent.com/aida-public/AB6AXuCT_wv_KU7DoVZIo7E-cpSXCt4vh0144Ql0HflRQEYlMwelRiojDqFYa9xr9RZXgPCZ4KYv6JTpOTGcFG8F10RnH7JY4DbL31AcIiUTgvIzF2hZU0xb9aIkP21g_Jt57ggUHH7AqkAqcq7jYSzQ74y-vKPw7q1-1pDsCODyeRv2OvcrFkts3QuPxvgFSm7U-IFntFAHxPVjnXP5_kYZQgdnhbDaM16zgnWoPjdBkjkN"
    ),
    "pasta": (
        "https://lh3.googleusercontent.com/aida-public/AB6AXuD3WPeifFzp5q7mLgfGXg09tlLKVzhVnJlT-EAbZfRrGAUIDUJcv7LNMP-1pzxuZYMvw-IsSZ1R1DiRxZtUTChpxO8iAy-yxGsTZU3tufayCCVr21vRa5zdPfJ-2buitndAN9aVpgfGECKPj5C26DaKSJ0Lryc3QNXDdHfJMrPJJv2UjG6JzZNX7lUxLk0gAw-bPuu_dsPc5xTLe2-vUciYrvYkMRG49Vcs_b0AQGsW"
    ),
    "onion": (
        "https://lh3.googleusercontent.com/aida-public/AB6AXuDIOb2D2ff9olj0DGATTQAUo5Z6j74YTAld1Rulw48TY0tBItS-_FP7CBAKj3jUuv-eY1dcGvrXkujwC4hNV5xM5BHFWdXWecpdhgE4Xqofe9BNwsgNlCvgBFxS5wvVGiEEDIcDNcAv9VznRZ6eDI1BVhaUT9m8RCrwWUPmJ56_-zTOyePIPDNZfPneZnrVs8zgpZl6jO4fU_1i_ogQUMXlx-m_WxfmpDjPwTNJYRl1"
    ),
    "chicken": (
        "https://lh3.googleusercontent.com/aida-public/AB6AXuD4NMOyoF7gk-3OaLtfrnL37uQ5FhOvLGAiukEk8uy3fgT_Z89PHFGXzknfGwoK55DF1AXh9L1Bq-nzPCwSaoR4ss_V-LeuMKVf5b9NBrDUXwwm58bBT8v0vK-8jDBNBbtkJPhToZ5VOKBFsVKFfzqtu49-NKkeXAE0_7Ke8hVkClCg_woV3LisavaqU7QgPA34GHIc_FsxRO7GkpxE9Kx12By1tx-I8zX9KbElmCYl"
    ),
}

# Emoji for dishes / intermediate items shown in steps and cards.
MEAL_TYPE_ICON = {"breakfast": "\U0001F305", "lunch": "\U0001F31E", "dinner": "\U0001F319"}


def meta(name):
    """(emoji, kcal, subtitle) with a safe default for unknown names."""
    return INGREDIENT_META.get(name, ("\U0001F37D\ufe0f", 0, ""))


def photo(name):
    return INGREDIENT_PHOTOS.get(name) if USE_PHOTOS else None


def pretty(name):
    """'tomato_sauce' -> 'Tomato sauce'"""
    return str(name).replace("_", " ").capitalize()

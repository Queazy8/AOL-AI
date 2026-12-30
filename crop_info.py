"""English name, Indonesian name and crop type for the 22 crops the model knows."""

CROPS = {
    "rice": ("Rice", "Padi", "Cereal"),
    "maize": ("Maize", "Jagung", "Cereal"),
    "chickpea": ("Chickpea", "Kacang arab", "Legume"),
    "kidneybeans": ("Kidney bean", "Kacang merah", "Legume"),
    "pigeonpeas": ("Pigeon pea", "Kacang gude", "Legume"),
    "mothbeans": ("Moth bean", "Kacang moth", "Legume"),
    "mungbean": ("Mung bean", "Kacang hijau", "Legume"),
    "blackgram": ("Black gram", "Kacang urad", "Legume"),
    "lentil": ("Lentil", "Kacang lentil (miju-miju)", "Legume"),
    "pomegranate": ("Pomegranate", "Delima", "Fruit"),
    "banana": ("Banana", "Pisang", "Fruit"),
    "mango": ("Mango", "Mangga", "Fruit"),
    "grapes": ("Grapes", "Anggur", "Fruit"),
    "watermelon": ("Watermelon", "Semangka", "Fruit"),
    "muskmelon": ("Muskmelon", "Melon", "Fruit"),
    "apple": ("Apple", "Apel", "Fruit"),
    "orange": ("Orange", "Jeruk", "Fruit"),
    "papaya": ("Papaya", "Pepaya", "Fruit"),
    "coconut": ("Coconut", "Kelapa", "Plantation crop"),
    "cotton": ("Cotton", "Kapas", "Fibre crop"),
    "jute": ("Jute", "Yute (goni)", "Fibre crop"),
    "coffee": ("Coffee", "Kopi", "Plantation crop"),
}


def crop_details(crop):
    """Returns the display name, Indonesian name and type. Unknown labels fall back to the raw label."""
    name, local_name, crop_type = CROPS.get(crop, (crop.title(), "-", "-"))
    return {"name": name, "local_name": local_name, "type": crop_type}

"""Plant identification and care recommendation service."""

from PIL import Image
from werkzeug.utils import secure_filename

PLANT_DATABASE = {
    'tomato': {
        'name': 'Tomato',
        'soil_type': 'Loamy, well-drained soil (pH 6.0-6.8)',
        'sunlight_hours': '6-8 hours of direct sunlight',
        'water_frequency': 'Water deeply 2-3 times per week; keep soil evenly moist',
        'fertilizer_type': 'Balanced organic compost or 5-10-10 NPK every 2 weeks',
        'temperature': '20-30°C (68-86°F)',
        'humidity': '50-70%',
        'growth_milestone': 'Harvest in 60-80 days when fruits are firm and red',
        'care_tips': [
            'Stake or cage plants to support heavy fruit.',
            'Mulch around the base to retain moisture.',
            'Remove lower leaves to improve airflow.',
        ],
    },
    'chilli': {
        'name': 'Chilli Pepper',
        'soil_type': 'Well-drained sandy loam (pH 6.0-7.0)',
        'sunlight_hours': '6-10 hours of full sun',
        'water_frequency': 'Water when top inch of soil is dry; avoid overwatering',
        'fertilizer_type': 'Low-nitrogen fertilizer (5-10-10) during flowering',
        'temperature': '20-30°C (68-86°F)',
        'humidity': '40-60%',
        'growth_milestone': 'Harvest in 60-90 days; pick when desired color is reached',
        'care_tips': [
            'Pinch early flowers for stronger plant growth.',
            'Wear gloves when handling hot varieties.',
            'Provide afternoon shade in very hot climates.',
        ],
    },
    'bellpepper': {
        'name': 'Bell Pepper',
        'soil_type': 'Rich, well-drained loam (pH 6.0-6.8)',
        'sunlight_hours': '6-8 hours of direct sunlight',
        'water_frequency': '1-2 inches of water per week; consistent moisture is key',
        'fertilizer_type': '5-10-10 NPK after first fruits appear',
        'temperature': '21-29°C (70-85°F)',
        'humidity': '50-70%',
        'growth_milestone': 'Harvest in 60-75 days when peppers are full-sized and glossy',
        'care_tips': [
            'Support plants with stakes as fruits develop.',
            'Harvest green or wait for red/yellow ripening.',
            'Avoid blossom-end rot with consistent watering.',
        ],
    },
    'strawberry': {
        'name': 'Strawberry',
        'soil_type': 'Acidic soil (pH 5.5-6.5) with good drainage',
        'sunlight_hours': '6-10 hours of sunlight daily',
        'water_frequency': 'Daily light watering; keep soil moist but not soggy',
        'fertilizer_type': 'Balanced 10-10-10 fertilizer every 4-6 weeks',
        'temperature': '15-25°C (59-77°F)',
        'humidity': '60-80%',
        'growth_milestone': 'Fruits in 60-90 days; harvest when fully red',
        'care_tips': [
            'Use straw mulch to keep berries off the soil.',
            'Remove runners to focus energy on fruiting.',
            'Protect from birds with netting during harvest.',
        ],
    },
    'lettuce': {
        'name': 'Lettuce',
        'soil_type': 'Loose, fertile soil rich in organic matter (pH 6.0-7.0)',
        'sunlight_hours': '4-6 hours; tolerates partial shade',
        'water_frequency': 'Keep soil consistently moist; water every 1-2 days',
        'fertilizer_type': 'Nitrogen-rich organic fertilizer every 2 weeks',
        'temperature': '10-20°C (50-68°F)',
        'humidity': '50-70%',
        'growth_milestone': 'Harvest outer leaves in 30-45 days or full head in 55-70 days',
        'care_tips': [
            'Plant in cool seasons to prevent bolting.',
            'Harvest in the morning for best crispness.',
            'Provide shade cloth in warm weather.',
        ],
    },
    'basil': {
        'name': 'Basil',
        'soil_type': 'Well-drained, fertile soil (pH 6.0-7.5)',
        'sunlight_hours': '6-8 hours of full sun',
        'water_frequency': 'Water when top soil feels dry; avoid wet leaves',
        'fertilizer_type': 'Light liquid fertilizer every 3-4 weeks',
        'temperature': '18-27°C (64-80°F)',
        'humidity': '40-60%',
        'growth_milestone': 'Begin harvesting leaves in 40-60 days',
        'care_tips': [
            'Pinch flower buds to encourage leaf growth.',
            'Harvest from the top to promote bushiness.',
            'Avoid overwatering to prevent root rot.',
        ],
    },
    'cucumber': {
        'name': 'Cucumber',
        'soil_type': 'Rich, well-drained soil (pH 6.0-7.0)',
        'sunlight_hours': '6-8 hours of direct sunlight',
        'water_frequency': '1 inch of water per week; increase during fruiting',
        'fertilizer_type': 'Compost at planting; side-dress with balanced fertilizer',
        'temperature': '18-32°C (65-90°F)',
        'humidity': '60-80%',
        'growth_milestone': 'Harvest in 50-70 days when firm and green',
        'care_tips': [
            'Use trellis to save space and improve airflow.',
            'Pick regularly to encourage more fruit.',
            'Water at the base to prevent powdery mildew.',
        ],
    },
    'eggplant': {
        'name': 'Eggplant',
        'soil_type': 'Sandy loam with high organic content (pH 5.5-6.5)',
        'sunlight_hours': '6-8 hours of full sun',
        'water_frequency': 'Deep watering 1-2 times per week',
        'fertilizer_type': '5-10-10 NPK when first fruits set',
        'temperature': '21-30°C (70-86°F)',
        'humidity': '50-70%',
        'growth_milestone': 'Harvest in 65-80 days when skin is glossy',
        'care_tips': [
            'Stake plants early for support.',
            'Harvest before skin becomes dull.',
            'Watch for flea beetles on young plants.',
        ],
    },
    'spinach': {
        'name': 'Spinach',
        'soil_type': 'Moist, nitrogen-rich soil (pH 6.5-7.5)',
        'sunlight_hours': '4-6 hours; prefers cooler conditions',
        'water_frequency': 'Keep soil evenly moist; water every 2-3 days',
        'fertilizer_type': 'Compost or nitrogen fertilizer at planting',
        'temperature': '10-20°C (50-68°F)',
        'humidity': '50-70%',
        'growth_milestone': 'Harvest baby leaves in 25-35 days',
        'care_tips': [
            'Grow in spring or fall for best results.',
            'Harvest outer leaves to allow regrowth.',
            'Provide shade in warm weather to delay bolting.',
        ],
    },
    'rose': {
        'name': 'Rose',
        'soil_type': 'Well-drained loam with compost (pH 6.0-6.5)',
        'sunlight_hours': '6+ hours of direct sunlight',
        'water_frequency': 'Deep watering 2-3 times per week',
        'fertilizer_type': 'Rose-specific fertilizer every 4-6 weeks in growing season',
        'temperature': '15-25°C (59-77°F)',
        'humidity': '40-60%',
        'growth_milestone': 'First blooms in 6-8 weeks after planting',
        'care_tips': [
            'Prune dead wood in early spring.',
            'Deadhead spent blooms to encourage new flowers.',
            'Ensure good airflow to prevent black spot.',
        ],
    },
}

PLANT_KEYWORDS = {
    'tomato': ['tomato', 'tomat'],
    'chilli': ['chilli', 'chili', 'chile', 'pepper_hot', 'jalapeno'],
    'bellpepper': ['bellpepper', 'bell_pepper', 'bell pepper', 'capsicum', 'sweet_pepper'],
    'strawberry': ['strawberry', 'strawberr'],
    'lettuce': ['lettuce', 'salad'],
    'basil': ['basil', 'herb_basil'],
    'cucumber': ['cucumber', 'cucum'],
    'eggplant': ['eggplant', 'aubergine', 'brinjal'],
    'spinach': ['spinach', 'palak'],
    'rose': ['rose', 'roses'],
}

DEFAULT_PLANT_INFO = {
    'name': 'General Greenhouse Plant',
    'soil_type': 'Well-drained potting mix with organic compost',
    'sunlight_hours': '4-8 hours depending on species',
    'water_frequency': 'Water when top 2 cm of soil feels dry',
    'fertilizer_type': 'Balanced slow-release fertilizer monthly',
    'temperature': '18-26°C (64-79°F)',
    'humidity': '50-70%',
    'growth_milestone': 'Monitor weekly growth and adjust care as needed',
    'care_tips': [
        'Ensure good drainage in pots and beds.',
        'Inspect leaves weekly for pests or disease.',
        'Rotate plants for even sunlight exposure.',
    ],
}


def get_plant_choices():
    """Return list of (id, display_name) for form dropdowns."""
    return [(key, data['name']) for key, data in PLANT_DATABASE.items()]


def get_plant_by_id(plant_id):
    """Return plant info dict by database key."""
    if plant_id and plant_id in PLANT_DATABASE:
        return dict(PLANT_DATABASE[plant_id])
    return dict(DEFAULT_PLANT_INFO)


def _identify_from_filename(filename):
    """Match plant type from filename keywords."""
    base_name = secure_filename(filename).lower().replace('_', ' ')
    for plant_id, keywords in PLANT_KEYWORDS.items():
        if any(keyword in base_name for keyword in keywords):
            return plant_id, PLANT_DATABASE[plant_id], 'filename'
    return None, None, None


def _analyze_image_colors(file_storage):
    """Use dominant colors as a simple heuristic for plant type."""
    try:
        file_storage.stream.seek(0)
        image = Image.open(file_storage.stream).convert('RGB')
        image.thumbnail((200, 200))
        pixels = list(image.getdata())

        red_score = green_score = yellow_score = dark_score = 0
        for r, g, b in pixels:
            brightness = (r + g + b) / 3
            if brightness < 40:
                dark_score += 1
            if r > g + 30 and r > b + 30:
                red_score += 1
            if g > r + 20 and g > b + 10:
                green_score += 1
            if r > 150 and g > 120 and b < 80:
                yellow_score += 1

        total = max(len(pixels), 1)
        scores = {
            'red': red_score / total,
            'green': green_score / total,
            'yellow': yellow_score / total,
            'dark': dark_score / total,
        }

        if scores['red'] > 0.12:
            if scores['yellow'] > 0.08:
                return 'bellpepper', PLANT_DATABASE['bellpepper'], 'image_color'
            if scores['red'] > 0.2:
                return 'strawberry', PLANT_DATABASE['strawberry'], 'image_color'
            return 'tomato', PLANT_DATABASE['tomato'], 'image_color'

        if scores['yellow'] > 0.1:
            return 'bellpepper', PLANT_DATABASE['bellpepper'], 'image_color'

        if scores['green'] > 0.35:
            if scores['dark'] > 0.15:
                return 'spinach', PLANT_DATABASE['spinach'], 'image_color'
            return 'lettuce', PLANT_DATABASE['lettuce'], 'image_color'

        if scores['green'] > 0.2 and scores['red'] > 0.05:
            return 'basil', PLANT_DATABASE['basil'], 'image_color'

    except Exception:
        pass
    finally:
        file_storage.stream.seek(0)

    return None, None, None


def identify_plant(file_storage, filename, selected_type=None):
    """
    Identify plant and return (info_dict, detection_method).
    Priority: user selection > filename > image color analysis > default.
    """
    if selected_type and selected_type in PLANT_DATABASE:
        return dict(PLANT_DATABASE[selected_type]), 'user_selected'

    plant_id, info, method = _identify_from_filename(filename)
    if info:
        return dict(info), method

    if file_storage:
        plant_id, info, method = _analyze_image_colors(file_storage)
        if info:
            return dict(info), method

    return dict(DEFAULT_PLANT_INFO), 'default'

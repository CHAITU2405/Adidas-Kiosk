import pandas as pd
import os
import re

def bmi(height, weight):
    return round(weight / ((height / 100) ** 2), 2)


def bmi_type(b):
    if b < 18.5:
        return "Underweight"
    elif b <= 22.9:
        return "Normal"
    elif b <= 24.9:
        return "Overweight"
    return "Obese"


def load_shoes_dataset():
    """Load shoes from CSV dataset"""
    csv_path = "adidas.csv"
    if not os.path.exists(csv_path):
        return None
    
    df = pd.read_csv(csv_path)
    shoes = df[df['category'] == 'Shoes'].copy()
    shoes = shoes[shoes['availability'] == 'InStock'].copy()
    
    # Clean price data
    shoes['selling_price'] = pd.to_numeric(shoes['selling_price'], errors='coerce')
    shoes = shoes.dropna(subset=['selling_price'])
    
    return shoes


def calculate_product_score(product, activity, surface, comfort, usage, style, budget, bt):
    """Calculate score for a product based on user preferences"""
    score = 0
    name_lower = str(product.get('name', '')).lower()
    desc_lower = str(product.get('description', '')).lower()
    price = product.get('selling_price', 0)
    
    # Activity matching
    if activity == "Running":
        if any(word in name_lower or word in desc_lower for word in ['run', 'boost', 'racer', 'adizero', 'ultraboost']):
            score += 3
        if surface == "Road":
            if any(word in name_lower or word in desc_lower for word in ['ultraboost', 'boost', 'cushion']):
                score += 2
        elif surface in ["Track", "Treadmill"]:
            if any(word in name_lower or word in desc_lower for word in ['adizero', 'lightweight', 'speed']):
                score += 2
    
    elif activity == "Gym/Training":
        if any(word in name_lower or word in desc_lower for word in ['training', 'gym', 'crossfit', 'workout']):
            score += 3
    
    elif activity == "Walking":
        if any(word in name_lower or word in desc_lower for word in ['walk', 'comfort', 'casual', 'everyday']):
            score += 3
    
    elif activity == "Outdoor":
        if any(word in name_lower or word in desc_lower for word in ['terrex', 'outdoor', 'trail', 'hiking', 'mountain']):
            score += 4
    
    elif activity == "Casual":
        if any(word in name_lower or word in desc_lower for word in ['casual', 'stan smith', 'superstar', 'samba', 'classic']):
            score += 3
    
    # Comfort preference
    if bt in ["Overweight", "Obese"]:
        if comfort == "Maximum Cushioning":
            if any(word in name_lower or word in desc_lower for word in ['boost', 'cushion', 'comfort', 'ultraboost']):
                score += 3
        elif comfort == "Balanced Support":
            if any(word in name_lower or word in desc_lower for word in ['support', 'stability', 'duramo']):
                score += 2
    else:
        if comfort == "Lightweight Speed":
            if any(word in name_lower or word in desc_lower for word in ['adizero', 'lightweight', 'speed', 'racer']):
                score += 3
        elif comfort == "Balanced Comfort":
            if any(word in name_lower or word in desc_lower for word in ['runfalcon', 'comfort', 'balanced']):
                score += 2
    
    # Usage frequency
    if usage == "Daily":
        if any(word in name_lower or word in desc_lower for word in ['boost', 'ultraboost', 'durable']):
            score += 2
    
    # Style preference
    if style == "Streetwear":
        if any(word in name_lower or word in desc_lower for word in ['stan smith', 'superstar', 'samba', 'classic', 'casual']):
            score += 3
    elif style == "Sporty":
        if any(word in name_lower or word in desc_lower for word in ['boost', 'adizero', 'performance', 'athletic']):
            score += 2
    elif style == "Minimal":
        if any(word in name_lower or word in desc_lower for word in ['minimal', 'simple', 'clean', 'essential']):
            score += 2
    
    # Budget matching
    if budget == "Low":
        if price <= 60:
            score += 2
        elif price > 100:
            score -= 1
    elif budget == "Mid":
        if 60 < price <= 100:
            score += 2
        elif price > 130:
            score -= 1
    elif budget == "High":
        if price > 100:
            score += 2
        elif price < 70:
            score -= 1
    
    return score


def recommend(height, weight, activity, surface=None, comfort=None, usage=None, style=None, budget=None):
    """
    Calculate shoe recommendations based on user inputs using actual dataset.
    
    Args:
        height: Height in cm
        weight: Weight in kg
        activity: Main activity (Running, Gym/Training, Walking, Outdoor, Casual)
        surface: Running surface (Road, Track, Treadmill) - required if activity is Running
        comfort: Comfort preference - required
        usage: Usage frequency (Daily, 3-4 times a week, Occasionally)
        style: Style preference (Sporty, Minimal, Streetwear)
        budget: Budget range (Low, Mid, High)
    
    Returns:
        dict with BMI info and ranked product recommendations from dataset
    """
    b = bmi(height, weight)
    bt = bmi_type(b)
    
    # Load shoes dataset
    shoes_df = load_shoes_dataset()
    
    if shoes_df is None or len(shoes_df) == 0:
        # Fallback to original system if dataset not available
        return {
            "bmi": b,
            "bmi_type": bt,
            "height": height,
            "weight": weight,
            "error": "Dataset not available"
        }
    
    # Calculate scores for all products
    scored_products = []
    for idx, row in shoes_df.iterrows():
        product = row.to_dict()
        score = calculate_product_score(product, activity, surface, comfort, usage, style, budget, bt)
        scored_products.append({
            'product': product,
            'score': score
        })
    
    # Sort by score (descending)
    scored_products.sort(key=lambda x: x['score'], reverse=True)
    
    # Get top 3 recommendations
    best_match = scored_products[0]['product'] if scored_products else None
    alternatives = [scored_products[i]['product'] for i in range(1, min(3, len(scored_products)))] if len(scored_products) > 1 else []
    
    # Format product data
    def format_product(p):
        if p is None:
            return None
        images = str(p.get('images', '')).split('~')
        
        # Parse original price (may have $ prefix)
        original_price = None
        orig_price_str = str(p.get('original_price', '')).strip()
        if orig_price_str and orig_price_str != 'nan':
            # Remove $ and convert
            orig_price_str = orig_price_str.replace('$', '').strip()
            try:
                original_price = float(orig_price_str)
            except:
                original_price = None
        
        return {
            'name': p.get('name', 'Unknown'),
            'price': float(p.get('selling_price', 0)),
            'original_price': original_price,
            'url': p.get('url', ''),
            'image': images[0] if images and images[0] else '',
            'images': images[:5],  # Limit to 5 images
            'description': str(p.get('description', ''))[:200] + '...' if len(str(p.get('description', ''))) > 200 else str(p.get('description', '')),
            'rating': float(p.get('average_rating', 0)) if p.get('average_rating') and str(p.get('average_rating')) != 'nan' else None,
            'reviews': int(p.get('reviews_count', 0)) if p.get('reviews_count') and str(p.get('reviews_count')) != 'nan' else 0,
            'color': p.get('color', ''),
            'sku': p.get('sku', '')
        }
    
    return {
        "bmi": b,
        "bmi_type": bt,
        "height": height,
        "weight": weight,
        "best_match": format_product(best_match),
        "alternatives": [format_product(alt) for alt in alternatives],
        "total_products": len(scored_products)
}
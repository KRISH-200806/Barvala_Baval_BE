from apps.business.models import Business, MainCategory
from apps.events.models import Announcements

# Map category name → banner image path (relative to MEDIA_ROOT)
CATEGORY_BANNER = {
    'ખોરાક અને પીણું': 'banners/banner_food.png',
    'કાપડ અને વસ્ત્ર': 'banners/banner_clothing.png',
    'આરોગ્ય સેવા':     'banners/banner_health.png',
    'બાંધકામ':         'banners/banner_construction.png',
    'શિક્ષણ':          'banners/banner_education.png',
}

# Update businesses — assign banner based on their category
updated = 0
for cat_name, image_path in CATEGORY_BANNER.items():
    try:
        cat = MainCategory.objects.get(name=cat_name)
        businesses = Business.objects.filter(business_type=cat, business_banner='')
        count = businesses.count()
        businesses.update(business_banner=image_path)
        print('Updated', count, 'businesses in [' + cat_name + '] with', image_path)
        updated += count
    except MainCategory.DoesNotExist:
        print('Category not found:', cat_name)

print()
print('Total businesses updated with banners:', updated)
print()

# Map announcement title → image path
ANNOUNCEMENT_IMAGES = {
    'બરવાળા બાવળ પરિવાર વાર્ષિક મિલન ૨૦૨૫':        'announcements/ann_family_gathering.png',
    'ગુજરાત સ્થાપના દિવસ ઉજવણી - ૧ મે ૨૦૨૫':  'announcements/ann_gujarat_day.png',
    'બરવાળા બાવળ પરિવાર રક્તદાન શિબિર - રાજકોટ':    'announcements/ann_blood_donation.png',
    'ઉત્તરાયણ ઉજવણી - મકરસંક્રાન્તિ ૨૦૨૫':    'announcements/ann_uttarayan.png',
    'નવરાત્રિ ગરબા ઉત્સવ - બરવાળા બાવળ પરિવાર':    'announcements/ann_navratri.png',
}

ann_updated = 0
for title, image_path in ANNOUNCEMENT_IMAGES.items():
    try:
        ann = Announcements.objects.get(title=title)
        ann.image = image_path
        ann.save()
        print('Updated announcement:', title)
        ann_updated += 1
    except Announcements.DoesNotExist:
        print('Announcement not found:', title)

print()
print('Total announcements updated with images:', ann_updated)
print()
print('=== DONE ===')

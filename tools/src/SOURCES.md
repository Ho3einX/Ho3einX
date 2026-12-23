Sources
=======

Stills (4K wallpapers, Ghost of Tsushima, Sucker Punch Productions / Sony Interactive Entertainment; fan wallpapers via wallpaperfeed.com):

* katana.webp: "Katana Through the Clouds", 3840x2160, https://wallpaperfeed.com/wallpaper/2175-katana-through-the-clouds
* masked-ronin.webp: "Masked Ronin", 3840x1630, https://wallpaperfeed.com/wallpaper/4339-masked-ronin-ghost-of-tsushima
* jin-red-leaves.webp: "Samurai Ronin Blade Digital Art", 5120x2143, https://wallpaperfeed.com/wallpaper/2224-samurai-ronin-blade-digital-art
* shadow-ronin.webp: "Shadow Ronin", 4796x2698, https://wallpaperfeed.com/wallpaper/3200-shadow-ronin-a-samurais-dark-legacy

Fonts (SIL Open Font License, Google Fonts): Shojumaru, Cantarell, Yuji Boku (subset).

Rebuild: pip install pillow fonttools brotli, then python tools/make_assets.py and python tools/make_readme.py

Cutouts (tools/src/cutouts): jin.png, shadow.png and katana.png are background removed crops of the stills above, made with rembg (isnet-general-use). Cards: python tools/make_cards.py

IPAGothic (tools/src/IPAGothic.ttf): IPA Font License v1.0, https://moji.or.jp/ipafont/license/ . Subset and embedded for the code rain and the code katana.

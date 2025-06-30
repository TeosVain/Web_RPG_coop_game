from django.contrib import admin

from maps.models import World, Map, Object, Terrain


@admin.register(World)
class WorldAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description', 'created_at')
    search_fields = ('name',)
    ordering = ('-created_at',)


@admin.register(Map)
class MapAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'width', 'height', 'created_at')
    search_fields = ('name',)
    ordering = ('-created_at',)

@admin.register(Object)
class ObjectAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'is_passable', 'block_vision')
    search_fields = ('name',)
    ordering = ('name',)


@admin.register(Terrain)
class TerrainAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'is_rigit', 'slow_down_factor')
    search_fields = ('name',)
    ordering = ('name',)



# class MapObjectInline(admin.TabularInline):
#     model = MapObject
#     extra = 0
#     fields = ('asset_id', 'x', 'y', 'width', 'height', 'is_obstacle')


# @admin.register(Map)
# class MapAdmin(admin.ModelAdmin):
#     list_display = ('id', 'name', 'width', 'height', 'created_at')
#     inlines = [TerrainTileInline, MapObjectInline]
#     change_list_template = "admin/map_change_list.html"  # для кнопки сверху

#     def get_urls(self):
#         urls = super().get_urls()
#         custom_urls = [
#             path("import-json/", self.admin_site.admin_view(self.import_json), name="map-import-json"),
#         ]
#         return custom_urls + urls

#     def import_json(self, request):
#         if request.method == "POST":
#             form = MapImportForm(request.POST, request.FILES)
#             if form.is_valid():
#                 json_file = form.cleaned_data["json_file"]
#                 try:
#                     data = json.load(json_file)
#                     # Пример структуры: {'name': 'Map1', 'width': 10, 'height': 10, 'terrain': [...], 'objects': [...]}
#                     map_obj = Map.objects.create(
#                         name=data['name'],
#                         width=data['width'],
#                         height=data['height']
#                     )
#                     for y, row in enumerate(data['terrain'], start=1):
#                         for x, tile_type in enumerate(row, start=1):
#                             TerrainTile.objects.create(
#                                 map=map_obj, x=x, y=y, tile_type=tile_type
#                             )
#                     for obj in data.get('objects', []):
#                         MapObject.objects.create(
#                             map=map_obj,
#                             asset_id=obj['asset_id'],
#                             x=obj['x'],
#                             y=obj['y'],
#                             width=obj['width'],
#                             height=obj['height'],
#                             is_obstacle=obj.get('is_obstacle', False)
#                         )
#                     self.message_user(request, f"Карта '{map_obj.name}' успешно импортирована.", messages.SUCCESS)
#                     return redirect("..")
#                 except Exception as e:
#                     print("Ошибка импорта:", e)
#                     traceback.print_exc()
#                     self.message_user(request, f"Ошибка импорта: {e}",
#                                       messages.ERROR)
#                 # except Exception as e:
#                 #     self.message_user(request, f"Ошибка импорта: {e}", messages.ERROR)
#         else:
#             form = MapImportForm()

#         return render(request, "admin/map_import_form.html", {"form": form})


# @admin.register(TerrainTile)
# class TerrainTileAdmin(admin.ModelAdmin):
#     list_display = ('id', 'map', 'x', 'y', 'tile_type')
#     list_filter = ('tile_type', 'map')
#     search_fields = ('tile_type',)
#     ordering = ('map', 'y', 'x')


# @admin.register(MapObject)
# class MapObjectAdmin(admin.ModelAdmin):
#     list_display = (
#         'id', 'map', 'asset_id', 'x', 'y', 'width', 'height', 'is_obstacle'
#     )
#     list_filter = ('is_obstacle', 'map', 'asset_id')
#     search_fields = ('asset_id',)
#     ordering = ('map', 'y', 'x')
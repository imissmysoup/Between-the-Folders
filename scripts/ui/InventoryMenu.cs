using Godot;
using System.Collections.Generic;

public partial class InventoryMenu : CanvasLayer
{
	[Export] public Font UiFont { get; set; }
	[Export] public Font NoteFont { get; set; }
	[Export] public Texture2D PaperTexture { get; set; } // Opsional: tekstur kertas PNG jika ingin custom

	private bool _isOpen = false;
	private Control _rootOverlay;
	private ItemList _itemList;
	private Label _itemTitleLabel;
	private RichTextLabel _itemDescLabel;

	private ItemList _noteList;
	private Label _noteTitleLabel;
	private RichTextLabel _noteBodyLabel;
	private Label _noteAuthorLabel;

	private const string BlurShaderCode = @"
shader_type canvas_item;
uniform sampler2D screen_texture : hint_screen_texture, filter_linear_mipmap;
uniform float blur_lod : hint_range(0.0, 5.0) = 2.4;
uniform vec4 tint_color : source_color = vec4(0.02, 0.02, 0.03, 0.48);

void fragment() {
	vec2 px = SCREEN_PIXEL_SIZE * 2.5;
	vec4 col = textureLod(screen_texture, SCREEN_UV, blur_lod) * 0.4;
	col += textureLod(screen_texture, SCREEN_UV + vec2(px.x, px.y), blur_lod) * 0.15;
	col += textureLod(screen_texture, SCREEN_UV + vec2(-px.x, px.y), blur_lod) * 0.15;
	col += textureLod(screen_texture, SCREEN_UV + vec2(px.x, -px.y), blur_lod) * 0.15;
	col += textureLod(screen_texture, SCREEN_UV + vec2(-px.x, -px.y), blur_lod) * 0.15;
	COLOR = mix(col, vec4(tint_color.rgb, 1.0), tint_color.a);
}";

	public override void _Ready()
	{
		Layer = 9;
		UiFont ??= GD.Load<Font>("res://assets/ui/georgia.ttf");
		NoteFont ??= GD.Load<Font>("res://assets/ui/LHANDW.TTF");

		BuildInventoryUi();
		_rootOverlay.Visible = false;

		if (GameManager.Instance != null)
			GameManager.Instance.InventoryUpdated += RefreshLists;
	}

	public override void _ExitTree()
	{
		if (GameManager.Instance != null)
			GameManager.Instance.InventoryUpdated -= RefreshLists;
	}

	public override void _Input(InputEvent @event)
	{
		if (GetTree().Paused) return;

		bool isTabPressed =
			(InputMap.HasAction("inventory") && @event.IsActionPressed("inventory")) ||
			(@event is InputEventKey k && k.Pressed && !k.Echo && k.Keycode == Key.Tab);

		if (isTabPressed)
		{
			if (_isOpen)
			{
				CloseInventory();
				GetViewport().SetInputAsHandled();
			}
			else if (CanOpenInventory())
			{
				OpenInventory();
				GetViewport().SetInputAsHandled();
			}
			return;
		}

		if (_isOpen && @event.IsActionPressed("pause"))
		{
			CloseInventory();
			GetViewport().SetInputAsHandled();
		}
	}

	private bool CanOpenInventory()
	{
		if (Input.MouseMode != Input.MouseModeEnum.Captured) return false;
		if (GameManager.Instance == null) return false;
		if (!GameManager.Instance.IsWakeUpDone) return false;
		if (GameManager.Instance.IsNoteOpen) return false;
		return true;
	}

	private void OpenInventory()
	{
		_isOpen = true;
		RefreshLists();
		_rootOverlay.Visible = true;
		Input.MouseMode = Input.MouseModeEnum.Visible;
		GameManager.Instance?.UpdatePrompt("");
	}

	private void CloseInventory()
	{
		_isOpen = false;
		_rootOverlay.Visible = false;
		Input.MouseMode = Input.MouseModeEnum.Captured;
	}

	private void RefreshLists()
	{
		if (GameManager.Instance == null) return;

		// 1. Subtab Inventory
		_itemList.Clear();
		IReadOnlyList<InventoryItemData> items = GameManager.Instance.GetInventoryItems();
		foreach (InventoryItemData item in items)
			_itemList.AddItem(item.Name);

		if (items.Count > 0)
		{
			_itemList.Select(0);
			OnItemSelected(0);
		}
		else
		{
			_itemTitleLabel.Text = "Inventory Empty";
			_itemDescLabel.Text = "You haven't picked up any items yet.";
		}

		// 2. Subtab Notes
		_noteList.Clear();
		IReadOnlyList<NoteData> notes = GameManager.Instance.GetSavedNotes();
		foreach (NoteData note in notes)
			_noteList.AddItem(note.Title);

		if (notes.Count > 0)
		{
			_noteList.Select(0);
			OnNoteSelected(0);
		}
		else
		{
			_noteTitleLabel.Text = "No Notes Yet";
			_noteBodyLabel.Text = "Notes that you have read will be kept here.";
			_noteAuthorLabel.Text = "";
		}
	}

	private void OnItemSelected(long index)
	{
		IReadOnlyList<InventoryItemData> items = GameManager.Instance?.GetInventoryItems();
		if (items == null || index < 0 || index >= items.Count) return;

		InventoryItemData item = items[(int)index];
		_itemTitleLabel.Text = item.Name;
		_itemDescLabel.Text = item.Description;
	}

	private void OnNoteSelected(long index)
	{
		IReadOnlyList<NoteData> notes = GameManager.Instance?.GetSavedNotes();
		if (notes == null || index < 0 || index >= notes.Count) return;

		NoteData note = notes[(int)index];
		_noteTitleLabel.Text = note.Title;
		_noteBodyLabel.Text = note.Content;
		_noteAuthorLabel.Text = note.Author;
	}

	private ShaderMaterial CreateBlurMaterial()
	{
		Shader shader = new() { Code = BlurShaderCode };
		return new ShaderMaterial { Shader = shader };
	}

	private StyleBox CreatePaperStyleBox()
	{
		if (PaperTexture != null)
		{
			return new StyleBoxTexture
			{
				Texture = PaperTexture,
				ContentMarginLeft = 22,
				ContentMarginRight = 22,
				ContentMarginTop = 18,
				ContentMarginBottom = 18
			};
		}

		StyleBoxFlat paper = new()
		{
			BgColor = new Color(0.91f, 0.86f, 0.75f, 1.0f), // Kertas arsip tua krem hangat
			BorderColor = new Color(0.55f, 0.46f, 0.34f, 1.0f),
			ShadowColor = new Color(0f, 0f, 0f, 0.35f),
			ShadowSize = 10,
			ContentMarginLeft = 22,
			ContentMarginRight = 22,
			ContentMarginTop = 18,
			ContentMarginBottom = 18
		};
		paper.SetCornerRadiusAll(3);
		paper.SetBorderWidthAll(2);
		return paper;
	}

	private void BuildInventoryUi()
	{
		// Latar belakang Blur penuh layar
		ColorRect blurBg = new() { Material = CreateBlurMaterial() };
		blurBg.SetAnchorsPreset(Control.LayoutPreset.FullRect);
		_rootOverlay = blurBg;
		AddChild(_rootOverlay);

		CenterContainer center = new();
		center.SetAnchorsPreset(Control.LayoutPreset.FullRect);
		_rootOverlay.AddChild(center);

		// Theme dengan georgia.ttf untuk seluruh elemen UI (Tab, Button, List, Label)
		Theme uiTheme = new();
		if (UiFont != null)
			uiTheme.DefaultFont = UiFont;

		PanelContainer mainPanel = new()
		{
			CustomMinimumSize = new Vector2(800, 500),
			Theme = uiTheme
		};
		StyleBoxFlat bg = new() { BgColor = new Color(0.10f, 0.10f, 0.12f, 0.94f) };
		bg.SetCornerRadiusAll(8);
		bg.SetBorderWidthAll(2);
		bg.BorderColor = new Color(0.32f, 0.32f, 0.36f);
		mainPanel.AddThemeStyleboxOverride("panel", bg);
		center.AddChild(mainPanel);

		MarginContainer margin = new();
		margin.AddThemeConstantOverride("margin_left", 20);
		margin.AddThemeConstantOverride("margin_right", 20);
		margin.AddThemeConstantOverride("margin_top", 16);
		margin.AddThemeConstantOverride("margin_bottom", 16);
		mainPanel.AddChild(margin);

		VBoxContainer outerVBox = new();
		outerVBox.AddThemeConstantOverride("separation", 12);
		margin.AddChild(outerVBox);

		// Header + Tombol Tutup (georgia.ttf)
		HBoxContainer header = new();
		outerVBox.AddChild(header);

		Label headerTitle = new() { Text = "INVENTORY", SizeFlagsHorizontal = Control.SizeFlags.ExpandFill };
		headerTitle.AddThemeFontSizeOverride("font_size", 24);
		header.AddChild(headerTitle);

		Button closeBtn = new() { Text = "Close (Tab / Esc)", CustomMinimumSize = new Vector2(150, 32) };
		closeBtn.AddThemeFontSizeOverride("font_size", 15);
		closeBtn.Pressed += CloseInventory;
		header.AddChild(closeBtn);

		// TabContainer (Subtab Inventory & Notes pakai georgia.ttf)
		TabContainer tabs = new() { SizeFlagsVertical = Control.SizeFlags.ExpandFill };
		tabs.AddThemeFontSizeOverride("font_size", 16);
		outerVBox.AddChild(tabs);

		// --- SUBTAB 1: INVENTORY ---
		HSplitContainer invSplit = new() { Name = "Inventory", SplitOffsets = new int[] { 230 }};
		tabs.AddChild(invSplit);

		_itemList = new ItemList { CustomMinimumSize = new Vector2(220, 0) };
		_itemList.AddThemeFontSizeOverride("font_size", 16);
		_itemList.ItemSelected += OnItemSelected;
		invSplit.AddChild(_itemList);

		MarginContainer itemDetailMargin = new();
		itemDetailMargin.AddThemeConstantOverride("margin_left", 16);
		itemDetailMargin.AddThemeConstantOverride("margin_top", 10);
		invSplit.AddChild(itemDetailMargin);

		VBoxContainer itemDetailBox = new();
		itemDetailBox.AddThemeConstantOverride("separation", 12);
		itemDetailMargin.AddChild(itemDetailBox);

		_itemTitleLabel = new Label();
		_itemTitleLabel.AddThemeFontSizeOverride("font_size", 24);
		itemDetailBox.AddChild(_itemTitleLabel);

		_itemDescLabel = new RichTextLabel { SizeFlagsVertical = Control.SizeFlags.ExpandFill };
		if (UiFont != null) _itemDescLabel.AddThemeFontOverride("normal_font", UiFont);
		_itemDescLabel.AddThemeFontSizeOverride("normal_font_size", 18);
		itemDetailBox.AddChild(_itemDescLabel);

		// --- SUBTAB 2: NOTES (Lembar Kertas + Font Tulisan Tangan LHANDW.TTF) ---
		HSplitContainer noteSplit = new() { Name = "Notes", SplitOffsets = new int[] { 230 }};
		tabs.AddChild(noteSplit);

		_noteList = new ItemList { CustomMinimumSize = new Vector2(220, 0) };
		_noteList.AddThemeFontSizeOverride("font_size", 16);
		_noteList.ItemSelected += OnNoteSelected;
		noteSplit.AddChild(_noteList);

		MarginContainer paperOuterMargin = new();
		paperOuterMargin.AddThemeConstantOverride("margin_left", 14);
		paperOuterMargin.AddThemeConstantOverride("margin_right", 8);
		paperOuterMargin.AddThemeConstantOverride("margin_top", 8);
		paperOuterMargin.AddThemeConstantOverride("margin_bottom", 8);
		noteSplit.AddChild(paperOuterMargin);

		PanelContainer paperPanel = new() { SizeFlagsHorizontal = Control.SizeFlags.ExpandFill, SizeFlagsVertical = Control.SizeFlags.ExpandFill };
		paperPanel.AddThemeStyleboxOverride("panel", CreatePaperStyleBox());
		paperOuterMargin.AddChild(paperPanel);

		VBoxContainer noteDetailBox = new();
		noteDetailBox.AddThemeConstantOverride("separation", 12);
		paperPanel.AddChild(noteDetailBox);

		Color inkColor = new Color(0.15f, 0.11f, 0.08f, 1.0f); // Warna tinta gelap di atas kertas

		_noteTitleLabel = new Label { HorizontalAlignment = HorizontalAlignment.Center };
		if (NoteFont != null) _noteTitleLabel.AddThemeFontOverride("font", NoteFont);
		_noteTitleLabel.AddThemeFontSizeOverride("font_size", 22);
		_noteTitleLabel.AddThemeColorOverride("font_color", inkColor);
		noteDetailBox.AddChild(_noteTitleLabel);

		_noteBodyLabel = new RichTextLabel { SizeFlagsVertical = Control.SizeFlags.ExpandFill };
		if (NoteFont != null) _noteBodyLabel.AddThemeFontOverride("normal_font", NoteFont);
		_noteBodyLabel.AddThemeFontSizeOverride("normal_font_size", 17);
		_noteBodyLabel.AddThemeColorOverride("default_color", inkColor);
		noteDetailBox.AddChild(_noteBodyLabel);

		_noteAuthorLabel = new Label { HorizontalAlignment = HorizontalAlignment.Right };
		if (NoteFont != null) _noteAuthorLabel.AddThemeFontOverride("font", NoteFont);
		_noteAuthorLabel.AddThemeFontSizeOverride("font_size", 17);
		_noteAuthorLabel.AddThemeColorOverride("font_color", inkColor);
		noteDetailBox.AddChild(_noteAuthorLabel);
	}
}

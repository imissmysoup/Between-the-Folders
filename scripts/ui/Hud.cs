using Godot;

public partial class Hud : CanvasLayer
{
	[Export] public Label RoomLabel { get; set; }
	[Export] public Label PromptLabel { get; set; }
	[Export] public TextureRect FlashlightIcon { get; set; }
	[Export] public Texture2D FlashlightOnTexture { get; set; }
	[Export] public Texture2D FlashlightOffTexture { get; set; }

	[ExportGroup("Note Styling")]
	[Export] public Control NotePanel { get; set; }
	[Export] public Label NoteTitle { get; set; }
	[Export] public RichTextLabel NoteBody { get; set; }
	[Export] public Label NoteAuthor { get; set; }
	[Export] public Button CloseNoteButton { get; set; }
	[Export] public Font UiFont { get; set; }
	[Export] public Font NoteFont { get; set; }
	[Export] public Texture2D PaperTexture { get; set; } // Opsional: tekstur kertas PNG

	private Tween _roomFadeTween;
	private string _displayedRoom = "";
	private ColorRect _noteBlurBg;
	private Label _feedbackLabel;
	private Tween _feedbackTween;

	private const string BlurShaderCode = @"
	shader_type canvas_item;
	uniform sampler2D screen_texture : hint_screen_texture, filter_linear_mipmap;
	uniform float blur_lod : hint_range(0.0, 5.0) = 2.4;
	uniform vec4 tint_color : source_color = vec4(0.02, 0.02, 0.03, 0.45);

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
		RoomLabel ??= GetNode<Label>("RoomLabel");
		PromptLabel ??= GetNode<Label>("PromptLabel");
		FlashlightIcon ??= GetNode<TextureRect>("FlashlightIcon");
		NotePanel ??= GetNodeOrNull<Control>("NotePanel");
		NoteAuthor ??= GetNodeOrNull<Label>("NotePanel/NoteAuthor");

		UiFont ??= GD.Load<Font>("res://assets/ui/georgia.ttf");
		NoteFont ??= GD.Load<Font>("res://assets/ui/LHANDW.TTF");

		SetupNotePaperAndBlur();
		SetupFeedbackLabel();

		PromptLabel.Text = "";
		PromptLabel.Visible = false;
		if (NotePanel != null) NotePanel.Visible = false;
		if (_noteBlurBg != null) _noteBlurBg.Visible = false;
		if (CloseNoteButton != null) CloseNoteButton.Pressed += CloseNote;

		RoomLabel.Text = "";
		RoomLabel.Modulate = new Color(1f, 1f, 1f, 0f);
		RoomLabel.Visible = false;

		if (GameManager.Instance != null)
		{
			GameManager.Instance.PromptChanged += OnPromptChanged;
			GameManager.Instance.FlashlightToggled += OnFlashlightToggled;
			GameManager.Instance.FlashlightAvailabilityChanged += OnFlashlightAvailabilityChanged;
			GameManager.Instance.RoomChanged += OnRoomChanged;
			GameManager.Instance.NoteOpened += OnNoteOpened;
			GameManager.Instance.FeedbackMessageRequested += OnFeedbackRequested;

			OnFlashlightAvailabilityChanged(GameManager.Instance.HasFlashlight);
			if (GameManager.Instance.IsLocationRevealed)
				OnRoomChanged(GameManager.Instance.CurrentRoomName);
		}
	}

	private void SetupNotePaperAndBlur()
	{
		if (NotePanel == null) return;

		// 1. Buat latar belakang Blur tepat di belakang NotePanel
		Shader shader = new() { Code = BlurShaderCode };
		_noteBlurBg = new ColorRect
		{
			Material = new ShaderMaterial { Shader = shader },
			Visible = false
		};
		_noteBlurBg.SetAnchorsPreset(Control.LayoutPreset.FullRect);
		AddChild(_noteBlurBg);
		MoveChild(_noteBlurBg, NotePanel.GetIndex());

		// 2. Gaya kertas tua pada NotePanel
		if (PaperTexture != null)
		{
			NotePanel.AddThemeStyleboxOverride("panel", new StyleBoxTexture { Texture = PaperTexture });
		}
		else
		{
			StyleBoxFlat paper = new()
			{
				BgColor = new Color(0.91f, 0.86f, 0.75f, 1.0f),
				BorderColor = new Color(0.55f, 0.46f, 0.34f, 1.0f),
				ShadowColor = new Color(0f, 0f, 0f, 0.55f),
				ShadowSize = 20
			};
			paper.SetCornerRadiusAll(3);
			paper.SetBorderWidthAll(3);
			NotePanel.AddThemeStyleboxOverride("panel", paper);
		}

		// 3. Font tulisan tangan (LHANDW.TTF) & warna tinta gelap untuk isi catatan
		Color inkColor = new Color(0.15f, 0.11f, 0.08f, 1.0f);

		if (NoteTitle != null)
		{
			if (NoteFont != null) NoteTitle.AddThemeFontOverride("font", NoteFont);
			NoteTitle.AddThemeColorOverride("font_color", inkColor);
		}

		if (NoteBody != null)
		{
			if (NoteFont != null) NoteBody.AddThemeFontOverride("normal_font", NoteFont);
			NoteBody.AddThemeColorOverride("default_color", inkColor);
		}

		if (NoteAuthor != null)
		{
			if (NoteFont != null) NoteAuthor.AddThemeFontOverride("font", NoteFont);
			NoteAuthor.AddThemeColorOverride("font_color", inkColor);
		}

		// 4. Font UI (georgia.ttf) untuk tombol Close
		if (CloseNoteButton != null && UiFont != null)
		{
			CloseNoteButton.AddThemeFontOverride("font", UiFont);
		}
	}

	public override void _ExitTree()
	{
		if (GameManager.Instance != null)
		{
			GameManager.Instance.PromptChanged -= OnPromptChanged;
			GameManager.Instance.FlashlightToggled -= OnFlashlightToggled;
			GameManager.Instance.FlashlightAvailabilityChanged -= OnFlashlightAvailabilityChanged;
			GameManager.Instance.RoomChanged -= OnRoomChanged;
			GameManager.Instance.NoteOpened -= OnNoteOpened;
			GameManager.Instance.FeedbackMessageRequested -= OnFeedbackRequested;
		}
	}

	public override void _Input(InputEvent @event)
	{
		if (NotePanel != null && NotePanel.Visible && @event.IsActionPressed("pause"))
		{
			CloseNote();
			GetViewport().SetInputAsHandled();
		}
	}

	private void OnPromptChanged(string text)
	{
		if (PromptLabel == null) return;
		PromptLabel.Text = text;
		PromptLabel.Visible = !string.IsNullOrEmpty(text);
	}

	private void OnFlashlightAvailabilityChanged(bool hasFlashlight)
	{
		if (FlashlightIcon != null)
			FlashlightIcon.Visible = hasFlashlight;
	}

	private void OnFlashlightToggled(bool isOn)
	{
		if (FlashlightIcon == null) return;

		if (isOn)
		{
			if (FlashlightOnTexture != null)
				FlashlightIcon.Texture = FlashlightOnTexture;
			FlashlightIcon.Modulate = new Color(1f, 1f, 1f, 1f);
		}
		else
		{
			if (FlashlightOffTexture != null)
			{
				FlashlightIcon.Texture = FlashlightOffTexture;
				FlashlightIcon.Modulate = new Color(1f, 1f, 1f, 1f);
			}
			else
			{
				FlashlightIcon.Modulate = new Color(1f, 1f, 1f, 0.25f);
			}
		}
	}

	private void OnRoomChanged(string roomName)
	{
		if (RoomLabel == null || string.IsNullOrEmpty(roomName)) return;
		if (roomName == _displayedRoom && RoomLabel.Modulate.A > 0.9f) return;

		_displayedRoom = roomName;
		_roomFadeTween?.Kill();
		_roomFadeTween = CreateTween();

		if (RoomLabel.Visible && RoomLabel.Modulate.A > 0.05f && !string.IsNullOrEmpty(RoomLabel.Text))
		{
			_roomFadeTween.TweenProperty(RoomLabel, "modulate:a", 0.0f, 0.35f);
			_roomFadeTween.TweenCallback(Callable.From(() => RoomLabel.Text = roomName));
			_roomFadeTween.TweenProperty(RoomLabel, "modulate:a", 1.0f, 0.45f);
		}
		else
		{
			RoomLabel.Text = roomName;
			RoomLabel.Modulate = new Color(1f, 1f, 1f, 0f);
			RoomLabel.Visible = true;
			_roomFadeTween.TweenProperty(RoomLabel, "modulate:a", 1.0f, 0.65f);
		}
	}

	private void OnNoteOpened(string title, string content, string author)
	{
		if (NotePanel == null) return;
		if (NoteTitle != null) NoteTitle.Text = title;
		if (NoteBody != null) NoteBody.Text = content;
		if (NoteAuthor != null)
		{
			NoteAuthor.Text = author;
			NoteAuthor.Visible = !string.IsNullOrEmpty(author);
		}
		if (_noteBlurBg != null) _noteBlurBg.Visible = true;
		NotePanel.Visible = true;
		Input.MouseMode = Input.MouseModeEnum.Visible;
	}

	private void CloseNote()
	{
		if (_noteBlurBg != null) _noteBlurBg.Visible = false;
		if (NotePanel != null) NotePanel.Visible = false;
		Input.MouseMode = Input.MouseModeEnum.Captured;
		GameManager.Instance?.NotifyNoteClosed();
	}
	
	private void SetupFeedbackLabel()
	{
		_feedbackLabel = new Label
		{
			HorizontalAlignment = HorizontalAlignment.Center,
			Modulate = new Color(1f, 1f, 1f, 0f),
			Visible = false,
			MouseFilter = Control.MouseFilterEnum.Ignore
		};
		_feedbackLabel.SetAnchorsPreset(Control.LayoutPreset.BottomWide);
		_feedbackLabel.OffsetTop = -145;
		_feedbackLabel.OffsetBottom = -105;
		if (UiFont != null) _feedbackLabel.AddThemeFontOverride("font", UiFont);
		_feedbackLabel.AddThemeFontSizeOverride("font_size", 22);
		AddChild(_feedbackLabel);
	}

	private void OnFeedbackRequested(string message)
	{
		if (_feedbackLabel == null) return;
		_feedbackTween?.Kill();
		_feedbackLabel.Text = message;
		_feedbackLabel.Modulate = new Color(1f, 1f, 1f, 0f);
		_feedbackLabel.Visible = true;

		_feedbackTween = CreateTween();
		_feedbackTween.TweenProperty(_feedbackLabel, "modulate:a", 1.0f, 0.15f);
		_feedbackTween.TweenInterval(1.7f);
		_feedbackTween.TweenProperty(_feedbackLabel, "modulate:a", 0.0f, 0.6f);
		_feedbackTween.Finished += () => _feedbackLabel.Visible = false;
	}
}

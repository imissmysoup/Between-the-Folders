using Godot;

public partial class PauseMenu : CanvasLayer
{
	[ExportGroup("UI Nodes (Hubungkan dari Scene Tree)")]
	[Export] public Button ResumeButton { get; set; }
	[Export] public Button MainMenuButton { get; set; }
	[Export] public Button QuitButton { get; set; }

	[ExportGroup("Scene, Audio & Blur")]
	[Export(PropertyHint.File, "*.tscn")]
	public string MainMenuScenePath { get; set; } = "res://scenes/ui/MainMenu.tscn";
	[Export] public AudioStream UiClickSfx { get; set; }
	[Export] public bool UseAutoBlurBackground { get; set; } = true;
	[Export] public bool EnableHoverScale { get; set; } = true;

	private AudioStreamPlayer _uiSfxPlayer;

	private const string PauseBlurShader = @"
shader_type canvas_item;
uniform sampler2D screen_texture : hint_screen_texture, filter_linear_mipmap;
uniform float blur_lod : hint_range(0.0, 5.0) = 2.6;
uniform vec4 tint_color : source_color = vec4(0.18, 0.19, 0.21, 0.56);

void fragment() {
	vec2 px = SCREEN_PIXEL_SIZE * 2.8;
	vec4 col = textureLod(screen_texture, SCREEN_UV, blur_lod) * 0.4;
	col += textureLod(screen_texture, SCREEN_UV + vec2(px.x, px.y), blur_lod) * 0.15;
	col += textureLod(screen_texture, SCREEN_UV + vec2(-px.x, px.y), blur_lod) * 0.15;
	col += textureLod(screen_texture, SCREEN_UV + vec2(px.x, -px.y), blur_lod) * 0.15;
	col += textureLod(screen_texture, SCREEN_UV + vec2(-px.x, -px.y), blur_lod) * 0.15;
	float leftVeil = smoothstep(0.55, 0.0, SCREEN_UV.x) * 0.22;
	COLOR = mix(col, vec4(tint_color.rgb, 1.0), clamp(tint_color.a + leftVeil, 0.0, 0.88));
}";

	public override void _Ready()
	{
		ProcessMode = ProcessModeEnum.Always;
		Visible = false;

		UiClickSfx ??= GD.Load<AudioStream>("res://assets/audio/sfx/ui_click.ogg");
		_uiSfxPlayer = new AudioStreamPlayer { ProcessMode = ProcessModeEnum.Always };
		AddChild(_uiSfxPlayer);

		if (UseAutoBlurBackground)
		{
			Shader shader = new() { Code = PauseBlurShader };
			ColorRect blurBg = new()
			{
				Material = new ShaderMaterial { Shader = shader },
				MouseFilter = Control.MouseFilterEnum.Ignore
			};
			blurBg.SetAnchorsPreset(Control.LayoutPreset.FullRect);
			AddChild(blurBg);
			MoveChild(blurBg, 0); // Taruh paling belakang agar tidak menutupi tombol buatanmu
		}

		WireButton(ResumeButton, TogglePause);
		WireButton(MainMenuButton, GoToMainMenu);
		WireButton(QuitButton, () => GetTree().Quit());
	}

	public override void _UnhandledInput(InputEvent @event)
	{
		if (@event.IsActionPressed("pause"))
		{
			TogglePause();
			GetViewport().SetInputAsHandled();
		}
	}

	public void TogglePause()
	{
		bool paused = !GetTree().Paused;
		GetTree().Paused = paused;
		Visible = paused;
		Input.MouseMode = paused ? Input.MouseModeEnum.Visible : Input.MouseModeEnum.Captured;
		PlayUiSfx(-8f, paused ? 0.95f : 1.05f);
	}

	private void WireButton(Button btn, System.Action onPressed)
	{
		if (btn == null) return;
		btn.MouseDefaultCursorShape = Control.CursorShape.PointingHand;
		btn.Pressed += () => onPressed?.Invoke();

		btn.MouseEntered += () =>
		{
			PlayUiSfx(-11f, 1.08f);
			if (!EnableHoverScale) return;
			btn.PivotOffset = new Vector2(0f, btn.Size.Y * 0.5f);
			Tween t = CreateTween();
			t.SetPauseMode(Tween.TweenPauseMode.Process);
			t.TweenProperty(btn, "scale", new Vector2(1.06f, 1.06f), 0.10f);
		};

		btn.MouseExited += () =>
		{
			if (!EnableHoverScale) return;
			Tween t = CreateTween();
			t.SetPauseMode(Tween.TweenPauseMode.Process);
			t.TweenProperty(btn, "scale", Vector2.One, 0.12f);
		};
	}

	private void PlayUiSfx(float volumeDb, float pitch)
	{
		if (UiClickSfx == null || _uiSfxPlayer == null) return;
		_uiSfxPlayer.Stream = UiClickSfx;
		_uiSfxPlayer.VolumeDb = volumeDb;
		_uiSfxPlayer.PitchScale = pitch;
		_uiSfxPlayer.Play();
	}

	private void GoToMainMenu()
	{
		GameManager.Instance?.PlayOneShotSfx(UiClickSfx, -4f, 0.94f, 0.98f);
		GetTree().Paused = false;
		Input.MouseMode = Input.MouseModeEnum.Visible;

		if (!string.IsNullOrEmpty(MainMenuScenePath))
			GetTree().ChangeSceneToFile(MainMenuScenePath);
	}
}

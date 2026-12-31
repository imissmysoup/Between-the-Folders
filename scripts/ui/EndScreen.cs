using Godot;

public partial class EndScreen : Node3D
{
	[ExportGroup("UI Nodes (Hubungkan dari Scene Tree)")]
	[Export] public Button PlayAgainButton { get; set; }
	[Export] public Button MainMenuButton { get; set; }
	[Export] public Button QuitButton { get; set; }

	[ExportGroup("Scene & Camera")]
	[Export(PropertyHint.File, "*.tscn")]
	public string ArchiveBuildingScenePath { get; set; } = "res://scenes/levels/ArchiveBuilding.tscn";
	[Export(PropertyHint.File, "*.tscn")]
	public string MainMenuScenePath { get; set; } = "res://scenes/ui/MainMenu.tscn";
	[Export] public Camera3D EndCamera { get; set; }

	[ExportGroup("Audio & Hover")]
	[Export] public AudioStream UiClickSfx { get; set; }
	[Export] public bool EnableHoverScale { get; set; } = true;

	private AudioStreamPlayer _uiSfxPlayer;
	private Vector3 _camBaseRot;
	private float _camTime = 0f;

	public override void _Ready()
	{
		GetTree().Paused = false;
		Input.MouseMode = Input.MouseModeEnum.Visible;

		EndCamera ??= GetNodeOrNull<Camera3D>("Camera3D");
		if (EndCamera != null)
			_camBaseRot = EndCamera.RotationDegrees;

		UiClickSfx ??= GD.Load<AudioStream>("res://assets/audio/sfx/ui_click.ogg");
		_uiSfxPlayer = new AudioStreamPlayer { ProcessMode = ProcessModeEnum.Always };
		AddChild(_uiSfxPlayer);

		WireButton(PlayAgainButton, OnPlayAgainPressed);
		WireButton(MainMenuButton, OnMainMenuPressed);
		WireButton(QuitButton, () => GetTree().Quit());
	}

	public override void _Process(double delta)
	{
		if (EndCamera == null) return;
		_camTime += (float)delta;
		EndCamera.RotationDegrees = _camBaseRot + new Vector3(
			Mathf.Sin(_camTime * 0.45f) * 0.25f,
			Mathf.Sin(_camTime * 0.30f) * 0.45f,
			0f
		);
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
			t.TweenProperty(btn, "scale", new Vector2(1.06f, 1.06f), 0.10f);
		};

		btn.MouseExited += () =>
		{
			if (!EnableHoverScale) return;
			Tween t = CreateTween();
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

	private void OnPlayAgainPressed()
	{
		GameManager.Instance?.PlayOneShotSfx(UiClickSfx, -4f, 0.94f, 0.98f);
		GameManager.Instance?.ResetProgress();
		if (!string.IsNullOrEmpty(ArchiveBuildingScenePath))
			GetTree().ChangeSceneToFile(ArchiveBuildingScenePath);
	}

	private void OnMainMenuPressed()
	{
		GameManager.Instance?.PlayOneShotSfx(UiClickSfx, -4f, 0.94f, 0.98f);
		GameManager.Instance?.ResetProgress();
		if (!string.IsNullOrEmpty(MainMenuScenePath))
			GetTree().ChangeSceneToFile(MainMenuScenePath);
	}
}

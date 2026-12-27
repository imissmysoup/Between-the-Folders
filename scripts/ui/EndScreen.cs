using Godot;

public partial class EndScreen : Control
{
	[Export] public Button PlayAgainButton { get; set; }
	[Export] public Button MainMenuButton { get; set; }

	[Export(PropertyHint.File, "*.tscn")]
	public string ArchiveBuildingScenePath { get; set; } = "res://scenes/levels/ArchiveBuilding.tscn";

	[Export(PropertyHint.File, "*.tscn")]
	public string MainMenuScenePath { get; set; } = "res://scenes/ui/MainMenu.tscn";

	public override void _Ready()
	{
		GetTree().Paused = false;
		Input.MouseMode = Input.MouseModeEnum.Visible; // Wajib agar kursor muncul kembali setelah keluar pintu

		if (PlayAgainButton != null)
			PlayAgainButton.Pressed += OnPlayAgainPressed;

		if (MainMenuButton != null)
			MainMenuButton.Pressed += OnMainMenuPressed;
	}

	private void OnPlayAgainPressed()
	{
		GameManager.Instance?.ResetProgress();
		if (!string.IsNullOrEmpty(ArchiveBuildingScenePath))
			GetTree().ChangeSceneToFile(ArchiveBuildingScenePath);
	}

	private void OnMainMenuPressed()
	{
		GameManager.Instance?.ResetProgress();
		if (!string.IsNullOrEmpty(MainMenuScenePath))
			GetTree().ChangeSceneToFile(MainMenuScenePath);
	}
}

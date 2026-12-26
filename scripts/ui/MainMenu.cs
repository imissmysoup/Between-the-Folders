using Godot;

public partial class MainMenu : Control
{
	[Export] public Button StartButton { get; set; }
	[Export] public Button QuitButton { get; set; }

	[Export(PropertyHint.File, "*.tscn")]
	public string FirstLevelScenePath { get; set; } = "res://scenes/levels/Level1Storage.tscn";

	public override void _Ready()
	{
		GetTree().Paused = false;
		Input.MouseMode = Input.MouseModeEnum.Visible;

		if (StartButton != null)
			StartButton.Pressed += OnStartPressed;

		if (QuitButton != null)
			QuitButton.Pressed += OnQuitPressed;
	}

	private void OnStartPressed()
	{
		GameManager.Instance?.ResetProgress();
		if (!string.IsNullOrEmpty(FirstLevelScenePath))
			GetTree().ChangeSceneToFile(FirstLevelScenePath);
	}

	private void OnQuitPressed()
	{
		GetTree().Quit();
	}
}

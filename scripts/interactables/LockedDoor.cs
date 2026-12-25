using Godot;

public partial class LockedDoor : Interactable
{
	[Export] public string RequiredKeyId { get; set; } = "key_1";
	[Export] public string LockedMessage { get; set; } = "Locked (Requires Key)";
	[Export(PropertyHint.File, "*.tscn")] public string NextScenePath { get; set; } = "";

	private bool _isOpen = false;

	public override string GetPrompt(Player player)
	{
		if (_isOpen) return "";
		if (!string.IsNullOrEmpty(RequiredKeyId) && !(GameManager.Instance?.HasKey(RequiredKeyId) ?? false))
			return LockedMessage;

		return "Press E to open door";
	}

	public override void Interact(Player player)
	{
		if (_isOpen) return;

		if (!string.IsNullOrEmpty(RequiredKeyId) && !(GameManager.Instance?.HasKey(RequiredKeyId) ?? false))
			return;

		_isOpen = true;

		if (!string.IsNullOrEmpty(NextScenePath))
		{
			GetTree().ChangeSceneToFile(NextScenePath);
		}
		else
		{
			// Jika pintu dalam level yang sama, putar pintu 90 derajat
			Tween tween = CreateTween();
			tween.TweenProperty(this, "rotation_degrees:y", RotationDegrees.Y + 90f, 0.5f);
		}
	}
}

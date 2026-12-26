using Godot;

public partial class LockedDoor : Interactable
{
	[Export] public string RequiredKeyId { get; set; } = "key_1";
	[Export] public string LockedMessage { get; set; } = "Locked (Requires Key)";
	[Export] public float OpenAngle { get; set; } = 90.0f;
	[Export] public float SwingDuration { get; set; } = 0.5f;
	[Export(PropertyHint.File, "*.tscn")] public string NextScenePath { get; set; } = "";

	private bool _isUnlocked = false;
	private bool _isOpen = false;
	private bool _isMoving = false;
	private float _closedYaw;

	public override void _Ready()
	{
		_closedYaw = RotationDegrees.Y;
		// Jika RequiredKeyId dikosongkan, pintu langsung tidak terkunci sejak awal
		_isUnlocked = string.IsNullOrEmpty(RequiredKeyId);
	}

	public override string GetPrompt(Player player)
	{
		if (_isMoving) return "";

		if (!_isUnlocked && !(GameManager.Instance?.HasKey(RequiredKeyId) ?? false))
			return LockedMessage;

		return _isOpen ? "Press E to close door" : "Press E to open door";
	}

	public override void Interact(Player player)
	{
		if (_isMoving) return;

		if (!_isUnlocked)
		{
			if (!(GameManager.Instance?.HasKey(RequiredKeyId) ?? false))
				return;

			_isUnlocked = true;
		}

		// Khusus pintu pindah scene (misal Pintu Utama ke EndScreen)
		if (!string.IsNullOrEmpty(NextScenePath))
		{
			GetTree().ChangeSceneToFile(NextScenePath);
			return;
		}

		_isMoving = true;
		_isOpen = !_isOpen;

		float targetYaw = _isOpen ? (_closedYaw + OpenAngle) : _closedYaw;

		Tween tween = CreateTween();
		tween.SetTrans(Tween.TransitionType.Quad).SetEase(Tween.EaseType.Out);
		tween.TweenProperty(this, "rotation_degrees:y", targetYaw, SwingDuration);
		tween.Finished += () => _isMoving = false;
	}
}

using Godot;

public partial class SequenceSwitch : Interactable
{
	[Export] public PhotoSequencePuzzle PuzzleManager { get; set; }
	[Export] public int SwitchId { get; set; } = 1;
	[Export] public string ItemLabel { get; set; } = "Photo #1";
	[Export] public Vector3 PressedLocalOffset { get; set; } = new Vector3(0f, 0f, -0.05f);

	private bool _isSelected = false;
	private Vector3 _initialPos;
	private Vector3 _pressedPos;

	public override void _Ready()
	{
		_initialPos = Position;
		_pressedPos = _initialPos + (Transform.Basis.Orthonormalized() * PressedLocalOffset);
	}

	public override string GetPrompt(Player player)
	{
		if (!(GameManager.Instance?.IsPhotoPuzzleUnlocked ?? false))
			return "";

		if (PuzzleManager == null || PuzzleManager.IsSolved || PuzzleManager.IsResetting)
			return "";

		return _isSelected ? $"{ItemLabel} (Pressed)" : $"E to press {ItemLabel}";
	}

	public override void Interact(Player player)
	{
		if (!(GameManager.Instance?.IsPhotoPuzzleUnlocked ?? false))
			return;

		if (_isSelected || PuzzleManager == null || PuzzleManager.IsSolved || PuzzleManager.IsResetting)
			return;

		PuzzleManager.RegisterPress(this);
	}

	public void SetSelectedVisual(bool selected)
	{
		_isSelected = selected;
		Vector3 target = selected ? _pressedPos : _initialPos;

		Tween tween = CreateTween();
		tween.TweenProperty(this, "position", target, 0.15f);
	}
}

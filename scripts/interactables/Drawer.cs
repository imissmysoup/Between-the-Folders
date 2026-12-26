using Godot;

public partial class Drawer : Interactable
{
	[Export] public string DrawerName { get; set; } = "drawer";
	[Export] public Vector3 LocalSlideOffset { get; set; } = new Vector3(0f, 0f, 0.45f);
	[Export] public float SlideDuration { get; set; } = 0.35f;

	private bool _isOpen = false;
	private bool _isMoving = false;
	private Vector3 _closedPosition;
	private Vector3 _openPosition;

	public override void _Ready()
	{
		_closedPosition = Position;
		_openPosition = _closedPosition + (Transform.Basis.Orthonormalized() * LocalSlideOffset);
	}

	public override string GetPrompt(Player player)
	{
		if (_isMoving) return "";
		return _isOpen
			? $"Press E to close {DrawerName}"
			: $"Press E to open {DrawerName}";
	}

	public override void Interact(Player player)
	{
		if (_isMoving) return;

		_isMoving = true;
		_isOpen = !_isOpen;

		Vector3 targetPos = _isOpen ? _openPosition : _closedPosition;

		Tween tween = CreateTween();
		tween.SetTrans(Tween.TransitionType.Quad).SetEase(Tween.EaseType.Out);
		tween.TweenProperty(this, "position", targetPos, SlideDuration);
		tween.Finished += () => _isMoving = false;
	}
}

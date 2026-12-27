using Godot;

public partial class RoomZone : Area3D
{
	[Export] public string RoomDisplayName { get; set; } = "Main Hall";

	public override void _Ready()
	{
		BodyEntered += OnBodyEntered;
	}

	private void OnBodyEntered(Node3D body)
	{
		if (body is Player)
		{
			GameManager.Instance?.SetRoomInfo(RoomDisplayName, true);
		}
	}
}

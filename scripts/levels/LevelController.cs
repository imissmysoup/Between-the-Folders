using Godot;

public partial class LevelController : Node3D
{
	[Export] public string RoomName { get; set; } = "Storage Room";
	[Export] public bool AllowSprintInRoom { get; set; } = false; // Set true hanya di Level 2 (Aula Utama)

	public override void _Ready()
	{
		// Tunggu 1 frame agar Hud sudah selesai subscribe ke GameManager
		CallDeferred(MethodName.ApplyRoomSettings);
	}

	private void ApplyRoomSettings()
	{
		GameManager.Instance?.SetRoomInfo(RoomName, AllowSprintInRoom);
	}
}

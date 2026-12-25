using Godot;

public partial class KeyPickup : Interactable
{
	[Export] public string KeyId { get; set; } = "key_1";
	[Export] public string KeyName { get; set; } = "Kunci Ruang Penyimpanan";

	public override string GetPrompt(Player player)
	{
		return $"Press E to take {KeyName}";
	}

	public override void Interact(Player player)
	{
		GameManager.Instance?.AddKey(KeyId);
		QueueFree();
	}
}

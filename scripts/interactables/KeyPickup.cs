using Godot;

public partial class KeyPickup : Interactable
{
	[Export] public string KeyId { get; set; } = "key_1";
	[Export] public string KeyName { get; set; } = "Storage Room Key";
	[Export(PropertyHint.MultilineText)]
	public string KeyDescription { get; set; } = "A worn key found inside the archive.";
	[Export] public AudioStream PickupSound { get; set; }

	public override string GetPrompt(Player player)
	{
		return $"E to take {KeyName}";
	}

	public override void Interact(Player player)
	{
		GameManager.Instance?.AddKey(KeyId, KeyName, KeyDescription);
		GameManager.Instance?.PlayOneShotSfx(PickupSound, -2f);
		QueueFree();
	}
}

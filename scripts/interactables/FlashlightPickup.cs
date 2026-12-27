using Godot;

public partial class FlashlightPickup : Interactable
{
	[Export] public string TutorialMessage { get; set; } = "Press F to toggle Flashlight";

	public override string GetPrompt(Player player)
	{
		return "E to take Flashlight";
	}

	public override void Interact(Player player)
	{
		player.AcquireFlashlight(TutorialMessage);
		QueueFree();
	}
}

# Library for spawning tutorial popups.
# Popup IDs use the pattern 628<three digit id>0.

sub GetMaxExpansionName {
    return "Kunark";
}

my $color_end        = "</font>";
my $color_legendary  = "<font color='#FF8000'>";
my $color_enchanted  = "<font color='#007BFF'>";
my $color_normal     = "<font color='#00FF00'>";
my $color_object     = "<font color='#FFFF00'>";

my %popups = (
    "power_source"  => 6280010,
    "welcome"       => 6280020,
    "self_buff"     => 6280030,
    "symp_tutorial" => 6280040,
);

my %popups_title = (
    6280010 => "Power Source Tutorial",
    6280020 => "Welcome to the Server",
    6280030 => "Suspended Buffs Tutorial",
    6280040 => "Sympathetic Strike Tutorial",
);

my %popups_text = (
    6280010 => "You've equipped an item in your Power Source slot. It will not grant stats while it sits there, but it will gain power as you earn experience.<br><br>"
        . "With enough experience, it can improve from $color_normal Normal$color_end to $color_enchanted Enchanted$color_end and eventually to $color_legendary Legendary$color_end quality.<br><br>"
        . "The first time that item gains experience in the slot, it becomes $color_object NO DROP$color_end. You can also speed growth up with your $color_object Consume Item$color_end AA by feeding it duplicate items.<br><br>"
        . "You may freely remove or swap items from the Power Source slot without losing progress.",

    6280020 => "Welcome to your new adventure.<br><br>"
        . "$color_normal First Steps$color_end<br>"
        . "* Use your $color_object Bazaar and Back$color_end AA whenever you want a fast trip to the Bazaar hub.<br>"
        . "* Speak with the $color_object Bazaar Greeter$color_end to begin your onboarding task if it is not already in your task window.<br>"
        . "* Hail a $color_object guild master$color_end to review a class before choosing it. You must confirm before the class is added.<br><br>"
        . "$color_normal Multiclass Basics$color_end<br>"
        . "* Your character can combine up to $color_object three classes$color_end.<br>"
        . "* Each added class expands your spells, abilities, gear access, and alternate advancements.<br>"
        . "* Think of your trio as your offense, your defense, and your utility working together.<br><br>"
        . "$color_normal Flavor$color_end<br>"
        . "The Bazaar is your crossroads: merchants, trainers, and strange opportunities all pass through it. Build a trio that feels like your own, then step back into the classic world with new tools in hand.<br><br>"
        . "$color_normal Reminder$color_end<br>"
        . "A level 5 tutorial for item leveling and the Power Source system can be shown later as a separate popup.",

    6280030 => "You have cast a buff on yourself. $color_legendary The Heroes' Journey$color_end has special quality-of-life rules for buffs.<br><br>"
        . "$color_object Self Buffs$color_end - Buffs you cast on yourself or your pet from memorized spells do not naturally expire.<br><br>"
        . "$color_object Group Buffs$color_end - Group buffs also persist while the group stays together in the same zone.<br><br>"
        . "$color_object Clicky Buffs$color_end - Click effects are handled separately and may suspend unless the item or spell remains available.<br><br>"
        . "$color_object Bard Songs$color_end - Beneficial songs automatically continue while memorized, while detrimental songs still require normal use.<br><br>"
        . "$color_object AA Abilities$color_end - Many short recast AA buffs also remain active until removed or dispelled.",

    6280040 => "You have found an item with, or capable of gaining, a $color_object Sympathetic Proc$color_end.<br><br>"
        . "These effects are some of the most valuable item bonuses on $color_legendary The Heroes' Journey$color_end.<br><br>"
        . "$color_object Sympathetic Strike$color_end adds extra damage when you cast damaging spells from your spell gems.<br><br>"
        . "$color_object Sympathetic Healing$color_end adds extra healing when you cast beneficial spells from your spell gems.<br><br>"
        . "Most of these are item click-style effects rather than worn buffs, so they often stack very well.",
);

my %popup_buttons = (
    6280010 => ["Review Later", "Never Show Again"],
    6280020 => ["Got It", "Never Show Again"],
    6280030 => ["Review Later", "Never Show Again"],
    6280040 => ["Review Later", "Never Show Again"],
);

sub get_popup_config {
    my $popup_id = shift;
    my $client   = shift || plugin::val('$client');

    return 0 if !popup_exists($popup_id) || !$client;

    return $client->GetBucket("popup-$popup_id-disabled");
}

sub set_popup_config {
    my $popup_id = shift;
    my $value    = shift;
    my $client   = shift || plugin::val('$client');

    return 0 if !popup_exists($popup_id) || !$client;

    $client->SetBucket("popup-$popup_id-disabled", $value);
    return 1;
}

sub popup_enabled {
    my $popup_id = shift;
    my $client   = shift || plugin::val('$client');

    return 0 if !popup_exists($popup_id) || !$client;
    return 0 if !plugin::MultiClassingEnabled();

    return get_popup_config($popup_id, $client) ? 0 : 1;
}

sub disable_tutorial_popup {
    my $popup_id = shift;
    my $client   = shift || plugin::val('$client');

    return 0 if !popup_exists($popup_id) || !$client;

    set_popup_config($popup_id, "true", $client);
    return 1;
}

sub popup_exists {
    my $popup_id = shift;

    return 1 if exists $popups_title{$popup_id} && exists $popups_text{$popup_id};
    return 0;
}

sub dispatch_popup {
    my $popup_identifier = shift;
    my $client           = shift || plugin::val('$client');
    my $popup_id         = exists $popups{$popup_identifier} ? $popups{$popup_identifier} : $popup_identifier;

    return 0 if !$client || !popup_exists($popup_id) || !popup_enabled($popup_id, $client);

    my $title       = $popups_title{$popup_id};
    my $text        = $popups_text{$popup_id};
    my $negative_id = $popup_id + 9;
    my $buttons     = 2;
    my $duration    = -1;
    my $button_1    = $popup_buttons{$popup_id}[0] || "OK";
    my $button_2    = $popup_buttons{$popup_id}[1] || "Never Show Again";

    $client->Popup2($title, $text, $popup_id, $negative_id, $buttons, $duration, $button_1, $button_2);
    return 1;
}

sub check_tutorial_popup_response {
    my $response_identifier = shift;
    my $client              = shift || plugin::val('$client');

    return if !$client;

    my $popup_id = $response_identifier - 9;

    if (popup_exists($popup_id)) {
        disable_tutorial_popup($popup_id, $client);
    }
}

1;

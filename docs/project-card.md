---
title: Brainling
summary: "A phone game about a creature that makes up its own mind: a small language model on the device is its brain. You talk to it, give it advice and send it on adventures. It works offline and sends nothing by itself."
tags: [game, android, godot, on-device-ai, small-language-models]
status: active
---

## What it is

Brainling is a game for Android phones, made for children of 10 and older.
You name a creature, describe it in your own words, talk to it and send it on adventures.
What it does there is its own choice, so all you can do is give it good advice.

![Three rooms of the game: a sleeping dragon in front of the stairs, an owl on a branch at night, and a giant snail asleep in a tunnel of slime.](assets/pictures/rooms.png)

## How it works

The creature's mind is Granite 4.0 350M, a language model small enough for a phone, trained further for this game to judge the advice it gets.
In each room of an adventure it reads where it is and picks one of the room's moves by a tool call.
At home it answers in plain chat.
What it lives through goes into its memory and comes with it into the next adventure.

Everything runs on the phone with llama.cpp, inside a game made with Godot.
There is no account and nothing is sent by itself. Only a report that a player sends about something the creature said leaves the phone, and the [privacy policy](privacy.md) says what is in it.

## Where it stands

The game is finished as a demo, with ten adventures, and is being prepared for Google Play.
The game's code is not public.
Pictures and news are on the [project site](index.md), and what the game is built with is on its [credits](credits.md) page.

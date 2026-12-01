import json
HOOK=[("F","Red hush, white lie"),("M","green in the hand"),("F","Gold on the statue"),("M","debt on the land"),("F","Say grace, pay price"),("M","pass the plate around"),("F","Somebody's story"),("M","just sold you the ground")]
L=[]
def add(sec,lines,who="M"):
    for l in lines:
        if isinstance(l,tuple): L.append({"sec":sec,"who":l[0],"text":l[1]})
        else: L.append({"sec":sec,"who":who,"text":l})
add("intro",["…and the children gather 'round the table…","…and the children gather 'round the table…"],"S")
add("verse1","""Fourteen twenty-one, no postcard, no pose
Wampanoag ground where the corn and the river rose
Massasoit came with a treaty in his fist
Not a friendship bracelet, not a harvest kiss
Three days of parley, guarded and grim
Peace on a timer with the fuse cut slim
Fifty years later the ledger turned red
But the postcard still hangs on the wall instead
Sarah Josepha Hale needed a national glue
Eighteen sixty-three, Lincoln signed it through
Civil War bleeding, needed a story to bind
So they reached in the past and they built them a shrine""".split("\n"))
add("hook1",HOOK); add("tag",[("M","—the ground"),("F","white… white… white…"),("M","—just sold you the ground")])
add("verse2","""Saint Nick was a bishop in Myra, no beard of snow
Gave his whole inheritance—that's the man you should know
Dutch brought Sinterklaas across the ocean wide
Irving gave him a pipe, Moore gave him a ride
Then Coca-Cola in the thirties, Sundblom's brush went red
Now the suit's a billboard and the sleigh's a brand instead
Tooth Fairy's a Chicago hint, nineteen-oh-eight
A mouse and a fairy and a quarter on the plate
Disney made her gentle, made her safe for the screen
Now every lost molar's a commercial machine""".split("\n"))
add("hook2",HOOK)
add("verse3","""Columbus got a day, then the day got renamed
Indigenous Peoples'—but the ledger's the same
Samhain had a veil where the harvest turned thin
Now it's candy and plastic and a costume you're in
Lupercalia underneath the lace
Easter bunny's a pagan in a Christian face
Every holiday's a palimpsest—scrape it and write
Somebody's profit dressed up as the light
Ask who set the table, ask who wrote the prayer
Ask who owns the glow when you're grateful in the chair""".split("\n"))
add("bridge","""Now I'm not here to ruin your dinner
I'm here to ask who catered the spread
Who wrote the menu, who set the price
And who got fed
'Cause gratitude without context is a debt you don't remember
And a myth without a mirror is a fire without an ember""".split("\n"))
add("final",[("F","Red hush, white lie—now you know the cost"),("M","Now you count the lost"),("F","Gold on the statue—now you own the ground"),("M","Now you own the ground"),("F","Say grace, pay price—pass the plate around"),("M","Pass the plate around"),("F","Somebody's story—now you wrote it down"),("M","Wrote it down, wrote it down")])
add("outro",[("S","…and the children gather 'round the table…"),("F","But who set the table… and who wrote the prayer…"),("M","The truth is still standing… if you look up from your chair…"),("S","…and the children gather 'round the table…"),("S","…and the children gather 'round the table…")])
json.dump(L,open("lines.json","w"),indent=1)
print(len(L))

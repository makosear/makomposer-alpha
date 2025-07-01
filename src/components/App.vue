<script>
import { newParagraph, storeParagraphs } from "../utils/paragraph";
import { applyDrag } from "../utils/applyDrag";
import ViewDialogue from "./ViewDialogue.vue";
import ViewParagraph from "./ViewParagraph.vue";
import JSZip from "jszip"; 

export default {
  components: { ViewDialogue, ViewParagraph },

  props: ["initialParagraphs"],

  data() {
    return {
      characters: {},

      /** @type {import("../paragraph").Paragraph[]} */
      paragraphs: this.initialParagraphs.map(obj =>
        newParagraph(obj.kind, obj.text, obj.characterSpeaking, obj.image)
      ),
      
      /** @type {number | null} */
      currentItem: null,
    }
  },

  watch: {
    // Monitor changes in the paragraphs array and save to localStorage
    paragraphs: storeParagraphs,
  },
    
  created() {
    this.doFetchCharacters().then(data => {
      this.characters = data;
    });
  },

  methods: {
    doCreateItem(index, type='dialogue') {
      const nextItems = this.paragraphs.slice();
      index = isNaN(index) ? nextItems.length : index;
      nextItems.splice(index, 0, newParagraph(type));
      this.paragraphs = nextItems;
    },

    doUpdateItem(index, property, value) {
      const nextItem = {...this.paragraphs[index], [property]: value};
      const nextItems = this.paragraphs.slice();
      nextItems.splice(index, 1, nextItem);
      this.paragraphs = nextItems;
    },

    doRemoveItem(index) {
      const proceed = window.confirm("Do you want to delete this paragraph? There's no undo.");
      if (proceed) {
        const nextItems = this.paragraphs.slice();
        nextItems.splice(index, 1);
        this.paragraphs = nextItems;
      }
    },

    doSelectItem(index) {
      this.currentItem = index;
    },

    doClearItems() {
      const proceed = window.confirm("Do you want to delete all the dialogue? There's no undo.");
      if (proceed) {
        this.paragraphs = [newParagraph('dialogue')];
      }
    },

    doFetchCharacters() {
      return window.fetch('/characters.json')
        .then(response => response.json())
    },

    async doFetchSprites(character) {
      // Try /characters/ first
      let response = await window.fetch(`/characters/${character}.json`);
      if (response.ok) {
        return response.json();
      }
      // Try /thl-characters/ next
      response = await window.fetch(`/thl-characters/${character}.json`);
      console.log("found thl-characters for", character);
      if (response.ok) {
        return response.json();
      }
      // If neither exists, throw a clear error
      throw new Error(`Failed to fetch sprites for character: ${character}`);
    },

    doDrop(dropResult) {
      this.paragraphs = applyDrag(this.paragraphs, dropResult);
    },

    paragraphIsCommand(text) {
      return text.startsWith("@");
    },

    doExportToCSV() {
      const fileName = "s11_b_queerkumi_a0_d035_m010_010";

      let csvContent = "Int (1),Int (2),String (3),String (4),String (5),String (6),String (7),String (8),String (9),String (10),String (11),String (12)\n";

      let luaContent = "";
      luaContent += `require(\"include\")\nfunction ${fileName}()\n`;
      luaContent += `\tField_Talk_Start(\"${fileName}\")\n`;

      let index = 0;
      for (let p of this.paragraphs) {
        let text = "";
        text += p.text.replace(/,/g, ' ');

        if (this.paragraphIsCommand(text)) {
          text.replace(/@/g, '');
          text = text.toLowerCase();

          const regexPlayBGM =  /playbgm\((\d+)\)/;
          let matchResult = text.match(regexPlayBGM);
          const songID = matchResult ? matchResult[1] : null;
          if (songID) { luaContent += `\tPlayEventBGM(${songID})\n`; continue;}
    
          if (text.match(stopbgm)) { luaContent += `StopBGM(1)\n`; continue;}

          continue; 
        }

       
        const character = p.characterSpeaking.trim() === "" ? "305" : p.characterSpeaking;
        let pic_voice = "pic_voice";
        if (character === "305") {
          text += "{fc(57e4f1)";
        }
        
        if (character === "305") {
          text += "}";
          pic_voice = "";
        }
        csvContent += `${(index + 1) * 10},${character},${text},${pic_voice},${text}\n`;
        //get the image id
        const image = p.image;
        const regex = /_(\d{4})\.png/;
        const matchResult = image?.match(regex);
        const imageID = matchResult ? matchResult[1] : null;
        if (character != "305") luaContent += `\tCameraMoveChrAutoSetEnv(EVENT_CAMERA_MOVE_TIME, KAGENSOKU_3, DOF_NAME, DOF_START_TIME)\n`;
        if (character != "305") luaContent += `\tChangeChrPicture(${character.toUpperCase()}, ${imageID})\n`
        luaContent += `\tMessage(${(index + 1 ) * 10})\n`
        index++;
      };


      luaContent += `\tField_Talk_End(1)\nend\nfunction main()\n\t${fileName}()\nend`;

      

      /*
        for each p. 
        you add 
          //gimmick being those little reactions sprites can have
          if (isGimmick) += CameraMoveChrManualSetEnv(${character}, EVENT_CAMERA_MOVE_TIME, KAGENSOKU_3, DOF_NAME, DOF_START_TIME)
          else += CameraMoveChrAutoSetEnv(EVENT_CAMERA_MOVE_TIME, KAGENSOKU_3, DOF_NAME, DOF_START_TIME)
          ChangeChrPicture(${character}, ${image})
          if (isGimmick) += EventCharacter{gimmick}(${character})
          Message(${index})

        these should be the default but THERE SHOULD WAYS TO HAVE THE FOLLOWING COMMANDS
        something like if p.text.startsWith("@")
            and then a switchCase for @bgm TALK_TALK
            @start_default_camera 
            @fade field
            @fade black
        += PlayEventBGM(${bgmId})
        cameraType1 = "com01_railcam"
        cameraType2 = "followCam_loc_01_01"
        += Field.SetTalkCamera("${cameraType1}, ${cameraType2}")
        += StartTalkCamera(true)
        += FadeIfNeeded(EVENT_KINDS_FIELD)

        if (isBGMPlaying) += StopBGM(1)
        += MessageClose()
        += FadeIfNeeded(EVENT_KINDS_BLACK)

        AND we have stuff if takumi is talking:

        OpenWipe(1, EVENT_WIPE_CAMERA_DEFAULT)
        Window.ChangeWipeEqualizer(true)
        CloseWipe()
          
      */
      

    
      const zip = new JSZip();
  
      

      zip.file(`${fileName}.csv`, csvContent);
    
      zip.file(`${fileName}.lua`, luaContent);
    
      zip.generateAsync({ type: "blob" }).then((blob) => {
        const link = document.createElement("a");
        link.href = URL.createObjectURL(blob);
        link.setAttribute("download", `${fileName}.zip`);
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
      });
    },
  },
}
</script>

<template>
  <ViewDialogue v-if="currentItem === null"
    :items="paragraphs"
  />
  <ViewParagraph v-else
    :index="currentItem"
  />
</template>

<script>
import Navbar from "./Navbar.vue";
import Button from "./Button.vue";

export default {
  components: { Navbar, Button },
  
  props: {
    initialContent: {
      type: String,
      default: ''
    }
  },

  data() {
    return {
      markdownText: this.initialContent
    }
  },
  methods: {
    handleSubmit() {
      this.$root.doProcessImportedMarkdown(this.markdownText);
    }
  }
}
// test
</script>

<template>
  <div>
    <Navbar>
      <Button
        @click="$root.cancelMarkdownImport()"
        label="&laquo; Back"
      />
      <div class="grow" />
      <Button
        @click="handleSubmit"
        label="Import and Replace"
        class="text-green-800 ring-green-500 bg-green-200"
      />
    </Navbar>
    <div class="m-2">
      <textarea
        class="w-full h-[75vh] p-2 ring-1 ring-slate-500 rounded-sm bg-slate-50 whitespace-pre-wrap font-mono"
        v-model="markdownText"
      ></textarea>
    </div>
  </div>
</template>
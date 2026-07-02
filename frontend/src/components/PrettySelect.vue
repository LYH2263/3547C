<template>
  <el-select
    class="pretty-select"
    v-bind="$attrs"
    :model-value="modelValue"
    @update:model-value="$emit('update:modelValue', $event)"
  >
    <slot />
  </el-select>
</template>

<script setup>
defineProps({
  modelValue: {
    type: [String, Number, Boolean],
    default: '',
  },
})

defineEmits(['update:modelValue'])
</script>

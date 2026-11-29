


import discord
from discord.ext import commands

from debug import printLog

class PageButton(discord.ui.View):
    def __init__(self, ctx, name, page, command:str="playlist"):
        super().__init__(timeout=60)
        self.ctx=ctx
        self.author=ctx.author
        self.name=name
        self.page=page
        self.command=command

    async def interaction_check(self, interaction: discord.Interaction):
        if interaction.user.id!=self.author.id:
            await interaction.response.send_message("You can't use these buttons.",ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Prev page", style=discord.ButtonStyle.grey)
    async def button1(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        await interaction.message.delete()
        cmd=self.ctx.bot.get_command(self.command)
        if self.page-1<0:
            printLog("debug","page lower limit reached message")
            await interaction.response.send_message("This is the first page. Beyond this point there are no secrets!")
            return
        await self.ctx.invoke(cmd,name=self.name,page=self.page-1)
        printLog("debug","prev page")

    @discord.ui.button(label="Next page", style=discord.ButtonStyle.grey)
    async def button2(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        await interaction.message.delete()
        cmd=self.ctx.bot.get_command(self.command)
        await self.ctx.invoke(cmd,name=self.name,page=self.page+1)
        printLog("debug","next page")


